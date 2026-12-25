"""AegisVision entry point: SAFE -> WARNING -> LOCKED state machine."""
import argparse
import logging
import time
from enum import Enum

import config

log = logging.getLogger("aegis")


class State(Enum):
    SAFE = "SAFE"
    WARNING = "WARNING"
    LOCKED = "LOCKED"


class ThreatEngine:
    def __init__(self):
        self.reset()

    def reset(self):
        self.state = State.SAFE
        self.hits = 0
        self.away_since = self.clear_since = None
        self.reason = ""

    def step(self, obs, now):
        """Feed each NEW observation once. Returns the state."""
        reason = "phone" if obs.phone else "bystander" if obs.bystander_facing else ""
        self.hits = self.hits + 1 if reason else 0
        confirmed = self.hits >= config.CONFIRM_FRAMES

        if obs.primary_present:
            self.away_since = None
        elif self.away_since is None:
            self.away_since = now
        # "away" is already debounced by time, so it locks without frame confirmation
        if config.AWAY_LOCK_S and self.away_since is not None and now - self.away_since >= config.AWAY_LOCK_S:
            reason, confirmed = reason or "user away", True

        if reason:
            self.reason, self.clear_since = reason, None
            if self.state != State.LOCKED:
                self.state = State.LOCKED if confirmed else State.WARNING
        elif self.state == State.WARNING:
            self.state = State.SAFE
        elif self.state == State.LOCKED:
            # Require primary user to be visible AND present continuously for COOLDOWN_S before unlocking
            if obs.primary_present:
                if self.clear_since is None:
                    self.clear_since = now
                elif now - self.clear_since >= config.COOLDOWN_S:
                    self.state = State.SAFE
            else:
                self.clear_since = None
        return self.state


def draw_debug(cv2, obs, state):
    view = obs.frame.copy()
    for (x1, y1, x2, y2), role, yaw, pitch in obs.faces:
        color = (0, 255, 0) if role == "USER" else (0, 0, 255)
        cv2.rectangle(view, (x1, y1), (x2, y2), color, 2)
        cv2.putText(view, f"{role} y{yaw:.0f} p{pitch:.0f}", (x1, max(y1 - 8, 15)), 0, 0.6, color, 2)
    for (x1, y1, x2, y2, conf) in getattr(obs, "phone_boxes", []):
        cv2.rectangle(view, (x1, y1), (x2, y2), (0, 165, 255), 2)
        cv2.putText(view, f"PHONE {conf:.2f}", (x1, max(y1 - 8, 15)), 0, 0.6, (0, 165, 255), 2)
    cv2.putText(view, f"{state.value} phone={obs.phone} bystander={obs.bystander_facing}",
                (10, 25), 0, 0.65, (0, 255, 255), 2)
    cv2.imshow("AegisVision debug", view)
    cv2.waitKey(1)


def main():
    ap = argparse.ArgumentParser(description="AegisVision privacy shield")
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--video", type=str, default=None, help="optional video file instead of live webcam")
    ap.add_argument("--dry-run", action="store_true", help="print states only: no overlay, no log")
    ap.add_argument("--debug", action="store_true", help="preview window with boxes and angles")
    ap.add_argument("--no-hud", action="store_true", help="hide the floating desktop status pill")
    ap.add_argument("--test-cloud", action="store_true", help="send a test alert to Serverpod Cloud and exit")
    args = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("PIL").setLevel(logging.WARNING)

    if args.test_cloud:
        from cloud_sync import push_alert
        ok = push_alert("diagnostic_ping", "SAFE")
        return 0 if ok else 1

    import threading
    from cloud_sync import push_alert
    from detector import Detector
    from overlay import Hotkeys, Shield, StatusHUD, make_root

    engine, hotkeys, detector = ThreatEngine(), Hotkeys(), Detector(args.camera, video_path=args.video)
    ctl = {"seq": 0, "snooze": 0.0, "paused": False, "quit": False, "code": 0}

    try:
        root = make_root()
    except Exception as exc:
        if not args.dry_run:
            log.error("Cannot start the overlay (%s). Use --dry-run.", exc)
            return 1
        root = None

    audit = None
    if not args.dry_run:
        try:
            from logger import AuditLog
            audit = AuditLog()
        except Exception as exc:
            log.error("Audit log OFF: %s", exc)

    def clear():
        engine.reset()
        shield.hide()
        ctl["snooze"] = time.monotonic() + config.SNOOZE_S
        hud.set_visible(True)
        hud.update_state("SNOOZED")
        log.info("Cleared; snoozing %.0f s.", config.SNOOZE_S)

    def toggle_pause():
        ctl["paused"] = not ctl["paused"]
        engine.reset()
        shield.hide()
        hud.set_visible(True)
        hud.update_state("PAUSED" if ctl["paused"] else "SAFE")
        log.info("Paused." if ctl["paused"] else "Resumed.")

    def request_quit():
        ctl["quit"] = True

    shield = Shield(root, clear)
    hud = StatusHUD(None if (args.dry_run or args.no_hud) else root, toggle_pause, request_quit)

    def tick():
        """One UI-thread cycle. Returns False to quit."""
        if ctl["quit"]:
            return False
        for key in hotkeys.poll():
            if key == "quit":
                return False
            if key == "clear":
                clear()
            if key == "pause":
                toggle_pause()
        if detector.failed:
            ctl["code"] = 1
            return False
        obs, now = detector.latest, time.monotonic()
        if obs is None or obs.seq == ctl["seq"]:
            return True
        ctl["seq"] = obs.seq
        if ctl["paused"]:
            hud.update_state("PAUSED")
        elif now < ctl["snooze"]:
            hud.update_state("SNOOZED")
        else:
            before = engine.state
            state = engine.step(obs, now)
            hud.update_state(state.value)
            if state != before:
                log.info("%s -> %s %s", before.value, state.value, engine.reason)
                if state == State.LOCKED and not args.dry_run:
                    hud.set_visible(False)
                    shield.show(engine.reason)
                    if audit:
                        threading.Thread(target=audit.record, args=(engine.reason, obs.frame), daemon=True).start()
                    threading.Thread(target=push_alert, args=(engine.reason, state.value), daemon=True).start()
                elif state == State.SAFE:
                    shield.hide()
                    hud.set_visible(True)
        if args.debug:
            draw_debug(detector.cv2, obs, engine.state)
        return True

    def loop():
        if tick():
            root.after(15, loop)
        else:
            root.quit()

    detector.start()
    log.info("AegisVision Shield running (Cloud: %s).", config.CLOUD_API_URL)
    log.info("Hotkeys: Ctrl+Alt+U clear, Ctrl+Alt+P pause, Ctrl+Alt+Q quit (Ctrl+C in dry run).")
    try:
        if root:
            root.after(15, loop)
            root.mainloop()
        else:
            while tick():
                time.sleep(0.015)
    except KeyboardInterrupt:
        pass
    finally:
        detector.stop()
        detector.join(timeout=3)
        if args.debug and hasattr(detector, "cv2"):
            try:
                detector.cv2.destroyAllWindows()
            except Exception:
                pass
        if audit:
            audit.close()
    return ctl["code"]


if __name__ == "__main__":
    raise SystemExit(main())

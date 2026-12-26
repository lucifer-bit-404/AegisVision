"""Encrypted audit log. Run `python logger.py` to list events."""
import datetime as dt
import json
import logging
import os
import sqlite3
import threading

from cryptography.fernet import Fernet, InvalidToken

import config

log = logging.getLogger("audit")


def _fernet():
    path = config.KEY_PATH
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(Fernet.generate_key())
        try:
            os.chmod(path, 0o600)   # limited effect on Windows
        except OSError:
            pass
    return Fernet(path.read_bytes())


class AuditLog:
    def __init__(self, db_path=None):
        target = db_path or config.DB_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        self.fernet = _fernet()
        self._lock = threading.Lock()
        self.db = sqlite3.connect(target, timeout=10.0, check_same_thread=False)
        try:
            self.db.execute("PRAGMA journal_mode=WAL;")
        except Exception:
            pass
        self.db.execute("CREATE TABLE IF NOT EXISTS events"
                        "(id INTEGER PRIMARY KEY, ts TEXT NOT NULL, payload BLOB NOT NULL)")

    def record(self, reason, frame=None):
        try:
            data = {"reason": reason}
            if config.SAVE_SNAPSHOTS and frame is not None:
                import base64
                import cv2
                ok, jpg = cv2.imencode(".jpg", frame)   # memory only, no image file
                if ok:
                    data["jpeg_b64"] = base64.b64encode(jpg.tobytes()).decode()
            encrypted = self.fernet.encrypt(json.dumps(data).encode())
            ts = dt.datetime.now().isoformat(timespec="seconds")
            with self._lock:
                with self.db:
                    self.db.execute(
                        "INSERT INTO events(ts, payload) VALUES (?, ?)",
                        (ts, encrypted),
                    )
        except Exception as exc:     # logging must never stop the shield
            log.error("Could not write audit event: %s", exc)

    def events(self, limit=20):
        with self._lock:
            rows = self.db.execute(
                "SELECT ts, payload FROM events ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        for ts, blob in rows:
            try:
                yield ts, json.loads(self.fernet.decrypt(blob))
            except InvalidToken:
                yield ts, {"reason": "<cannot decrypt: different key>"}

    def count(self):
        with self._lock:
            row = self.db.execute("SELECT COUNT(*) FROM events").fetchone()
        return int(row[0]) if row else 0

    def close(self):
        with self._lock:
            self.db.close()

    def clear(self):
        with self._lock:
            with self.db:
                self.db.execute("DELETE FROM events")


if __name__ == "__main__":
    import sys
    audit = AuditLog()
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "--clear":
            audit.clear()
            print("All audit logs cleared.")
        else:
            items = list(audit.events(limit=50))
            if not items:
                print("No audit events recorded yet.")
            for ts, data in items:
                print(ts, data["reason"], "[snapshot]" if "jpeg_b64" in data else "")
    finally:
        audit.close()

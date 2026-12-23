"""Webcam capture, face/head-pose analysis and optional phone check, in one worker thread."""
import logging
import math
import os
import threading
import time
from dataclasses import dataclass, field

import config

log = logging.getLogger("detector")

# MediaPipe landmark ids: nose, chin, two outer eye corners, two mouth corners
LANDMARKS = (1, 152, 33, 263, 61, 291)
# Generic head model (approx. mm; x right, y down, z away from camera)
MODEL_3D = ((0, 0, 0), (0, 63.6, 12.5), (-43.3, -32.7, 26), (43.3, -32.7, 26),
            (-28.9, 28.9, 24.1), (28.9, 28.9, 24.1))


@dataclass
class Observation:
    seq: int
    primary_present: bool      # primary user visible AND facing the screen
    bystander_facing: bool
    phone: bool
    faces: list = field(default_factory=list)  # (box, role, yaw, pitch)
    frame: object = None


class Detector(threading.Thread):
    def __init__(self, camera_index=0):
        super().__init__(daemon=True)
        self.camera_index = camera_index
        self.latest = None
        self.failed = False
        self._halt = threading.Event()
        self._primary = None       # (cx, cy)
        self._primary_seen = 0.0
        self._phone_hits = 0
        self._yolo = None

    def stop(self):
        self._halt.set()

    def _open_camera(self):
        backends = [self.cv2.CAP_DSHOW, self.cv2.CAP_ANY] if os.name == "nt" else [self.cv2.CAP_ANY]
        for backend in backends:
            cap = self.cv2.VideoCapture(self.camera_index, backend)
            if cap.isOpened():
                cap.set(self.cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_W)
                cap.set(self.cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_H)
                cap.set(self.cv2.CAP_PROP_BUFFERSIZE, 1)
                return cap
            cap.release()
        return None

    def _load_phone_model(self):
        # Only load local weights: never let the library download anything at runtime.
        if not (config.PHONE_ENABLED and config.PHONE_WEIGHTS.is_file()):
            log.warning("Phone check OFF (disabled, or %s not found).", config.PHONE_WEIGHTS.name)
            return
        try:
            os.environ["YOLO_OFFLINE"] = "True"
            from ultralytics import YOLO, settings
            settings.update({"sync": False})   # disable analytics
            self._yolo = YOLO(str(config.PHONE_WEIGHTS))
            log.info("Phone check ON.")
        except Exception as exc:
            log.warning("Phone check OFF: %s", exc)

    def _head_pose(self, lm, w, h):
        """Return (yaw, pitch) in degrees relative to the face-to-camera line."""
        np, cv2 = self.np, self.cv2
        pts = np.array([(lm[i].x * w, lm[i].y * h) for i in LANDMARKS], dtype=np.float64)
        cam = np.array([[w, 0, w / 2], [0, w, h / 2], [0, 0, 1]], dtype=np.float64)  # focal ~ width
        ok, rvec, tvec = cv2.solvePnP(
            np.array(MODEL_3D, dtype=np.float64), pts, cam, None,
            np.zeros((3, 1)), np.array([[0.0], [0.0], [600.0]]), True, cv2.SOLVEPNP_ITERATIVE)
        if not ok:
            return None
        fx, fy, fz = cv2.Rodrigues(rvec)[0] @ np.array([0.0, 0.0, -1.0])
        tx, ty, tz = tvec.ravel()
        yaw = math.degrees(math.atan2(fx, -fz) - math.atan2(-tx, tz))
        pitch = math.degrees(math.atan2(fy, math.hypot(fx, fz)) - math.atan2(-ty, math.hypot(tx, tz)))
        return (yaw + 180) % 360 - 180, pitch

    def _pick_primary(self, boxes, w, h):
        now = time.monotonic()
        centers = [((x1 + x2) / 2 / w, (y1 + y2) / 2 / h) for x1, y1, x2, y2 in boxes]
        big = [i for i, b in enumerate(boxes) if (b[2] - b[0]) / w >= config.PRIMARY_MIN_WIDTH]
        if self._primary and now - self._primary_seen < config.PRIMARY_REACQUIRE_S:
            big_candidates = [i for i in big if math.dist(centers[i], self._primary) <= config.PRIMARY_MAX_JUMP]
            if big_candidates:
                score = lambda i: -math.dist(centers[i], self._primary)
                best = max(big_candidates, key=score)
                self._primary, self._primary_seen = centers[best], now
                return best
            # Sudden movement or tracking jitter: reset primary to allow immediate reacquisition
            self._primary = None

        if not big:
            return None
        score = lambda i: (boxes[i][2] - boxes[i][0]) / w - 0.5 * math.dist(centers[i], (0.5, 0.5))
        best = max(big, key=score)
        self._primary, self._primary_seen = centers[best], now
        return best

    def _phone_check(self, frame, seq):
        if self._yolo and seq % config.PHONE_EVERY_N == 0:
            try:  # COCO class 67 = cell phone
                res = self._yolo(frame, classes=[67], conf=config.PHONE_CONF, verbose=False)[0]
                self._phone_hits = self._phone_hits + 1 if len(res.boxes) else 0
            except Exception as exc:
                log.warning("Phone check disabled after error: %s", exc)
                self._yolo, self._phone_hits = None, 0
        return self._phone_hits >= config.PHONE_CONFIRM_HITS

    def _analyse(self, mesh, frame, seq):
        h, w = frame.shape[:2]
        result = mesh.process(self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB))
        marks = [f.landmark for f in (result.multi_face_landmarks or [])]
        boxes = [(min(p.x for p in lm) * w, min(p.y for p in lm) * h,
                  max(p.x for p in lm) * w, max(p.y for p in lm) * h) for lm in marks]
        primary = self._pick_primary(boxes, w, h)
        obs = Observation(seq, False, False, self._phone_check(frame, seq), frame=frame)
        for i, (lm, box) in enumerate(zip(marks, boxes)):
            pose = self._head_pose(lm, w, h)
            if pose is None:
                continue
            facing = abs(pose[0]) <= config.YAW_LIMIT_DEG and abs(pose[1]) <= config.PITCH_LIMIT_DEG
            if i == primary:
                obs.primary_present = facing
            else:
                obs.bystander_facing |= facing
            obs.faces.append((tuple(map(int, box)), "USER" if i == primary else "OTHER", *pose))
        return obs

    def run(self):
        cap = None
        try:
            import cv2
            import mediapipe as mp
            import numpy as np
            self.cv2, self.np = cv2, np
            self._load_phone_model()
            mesh = mp.solutions.face_mesh.FaceMesh(
                max_num_faces=config.MAX_FACES,
                min_detection_confidence=config.MIN_DETECTION_CONF)
            cap = self._open_camera()
            if cap is None:
                raise RuntimeError(f"Cannot open camera {self.camera_index}. Try --camera 1.")
            seq = fails = 0
            while not self._halt.is_set():
                ok, frame = cap.read() if cap else (False, None)
                if not ok:
                    fails += 1
                    if fails % 30 == 0:
                        log.error("No frames from camera; reopening.")
                        if cap:
                            cap.release()
                        cap = self._open_camera()
                    time.sleep(0.05)
                    continue
                fails, seq = 0, seq + 1
                self.latest = self._analyse(mesh, frame, seq)
        except AttributeError as exc:
            log.error("%s. Wrong MediaPipe version? Install from requirements.txt.", exc)
            self.failed = True
        except Exception:
            log.exception("Detector stopped.")
            self.failed = True
        finally:
            if cap:
                cap.release()

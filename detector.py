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
    faces: list = field(default_factory=list)        # (box, role, yaw, pitch)
    phone_boxes: list = field(default_factory=list)  # (x1, y1, x2, y2, conf)
    frame: object = None


class Detector(threading.Thread):
    def __init__(self, camera_index=0, video_path=None):
        super().__init__(daemon=True)
        self.camera_index = camera_index
        self.video_path = video_path
        self.latest = None
        self.failed = False
        self._halt = threading.Event()
        self._primary = None       # (cx, cy)
        self._primary_seen = 0.0
        self._phone_hits = 0
        self._last_phone_boxes = []
        self._yolo = None
        self._use_tasks = False
        self._landmarker = None

    def stop(self):
        self._halt.set()

    def _open_camera(self):
        if self.video_path:
            cap = self.cv2.VideoCapture(str(self.video_path))
            return cap if cap.isOpened() else None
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
            log.info("Phone check ON (%s).", config.PHONE_WEIGHTS.name)
        except Exception as exc:
            log.warning("Phone check OFF: %s", exc)

    def _load_face_model(self):
        mp = self.mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
            self._use_tasks = False
            log.info("Face engine: MediaPipe FaceMesh (solutions).")
            return mp.solutions.face_mesh.FaceMesh(
                max_num_faces=config.MAX_FACES,
                min_detection_confidence=config.MIN_DETECTION_CONF,
                min_tracking_confidence=config.MIN_DETECTION_CONF,
            )

        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision

        model_path = config.BASE_DIR / "face_landmarker.task"
        if not model_path.is_file():
            log.info("Downloading MediaPipe face_landmarker.task model...")
            import urllib.request
            url = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
            urllib.request.urlretrieve(url, model_path)

        options = vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.IMAGE,
            num_faces=config.MAX_FACES,
            min_face_detection_confidence=config.MIN_DETECTION_CONF,
            min_face_presence_confidence=config.MIN_DETECTION_CONF,
            min_tracking_confidence=config.MIN_DETECTION_CONF,
        )
        self._landmarker = vision.FaceLandmarker.create_from_options(options)
        self._use_tasks = True
        log.info("Face engine: MediaPipe Tasks FaceLandmarker (%s).", model_path.name)
        return None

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
                best = max(big_candidates, key=lambda i: -math.dist(centers[i], self._primary))
                self._primary, self._primary_seen = centers[best], now
                return best
            self._primary = None

        if not big:
            return None
        best = max(big, key=lambda i: (boxes[i][2] - boxes[i][0]) / w - 0.5 * math.dist(centers[i], (0.5, 0.5)))
        self._primary, self._primary_seen = centers[best], now
        return best

    def _phone_check(self, frame, seq):
        if self._yolo and seq % config.PHONE_EVERY_N == 0:
            try:  # COCO class 67 = cell phone
                res = self._yolo(frame, classes=[67], conf=config.PHONE_CONF, verbose=False)[0]
                boxes = []
                for box in res.boxes.data.tolist():
                    x1, y1, x2, y2, conf = box[:5]
                    boxes.append((int(x1), int(y1), int(x2), int(y2), float(conf)))
                self._last_phone_boxes = boxes
                self._phone_hits = self._phone_hits + 1 if boxes else 0
            except Exception as exc:
                log.warning("Phone check disabled after error: %s", exc)
                self._yolo, self._phone_hits, self._last_phone_boxes = None, 0, []
        return self._phone_hits >= config.PHONE_CONFIRM_HITS, list(self._last_phone_boxes)

    def _analyse(self, mesh, frame, seq):
        h, w = frame.shape[:2]
        rgb = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        if self._use_tasks and self._landmarker:
            mp_image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
            result = self._landmarker.detect(mp_image)
            marks = list(result.face_landmarks or [])
        else:
            result = mesh.process(rgb)
            marks = [f.landmark for f in (result.multi_face_landmarks or [])]

        boxes = [(min(p.x for p in lm) * w, min(p.y for p in lm) * h,
                  max(p.x for p in lm) * w, max(p.y for p in lm) * h) for lm in marks]
        primary = self._pick_primary(boxes, w, h)
        phone_detected, phone_boxes = self._phone_check(frame, seq)
        obs = Observation(seq, False, False, phone_detected, phone_boxes=phone_boxes, frame=frame)
        for i, (lm, box) in enumerate(zip(marks, boxes)):
            pose = self._head_pose(lm, w, h)
            if pose is None:
                continue
            yaw, pitch = pose
            facing = abs(yaw) <= config.YAW_LIMIT_DEG and abs(pitch) <= config.PITCH_LIMIT_DEG
            if i == primary:
                obs.primary_present = facing
            else:
                obs.bystander_facing |= facing
            role = "USER" if i == primary else "BYSTANDER"
            obs.faces.append((tuple(map(int, box)), role, yaw, pitch))
        return obs

    def run(self):
        cap = None
        mesh = None
        try:
            import cv2
            import mediapipe as mp
            import numpy as np
            self.cv2, self.np, self.mp = cv2, np, mp
            self._load_phone_model()
            mesh = self._load_face_model()
            cap = self._open_camera()
            if cap is None:
                target = self.video_path or f"camera {self.camera_index}"
                raise RuntimeError(f"Cannot open {target}. Try --camera 1.")
            seq = fails = 0
            while not self._halt.is_set():
                ok, frame = cap.read() if cap else (False, None)
                if not ok:
                    if self.video_path:
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        continue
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
        except Exception:
            log.exception("Detector stopped.")
            self.failed = True
        finally:
            if cap:
                cap.release()
            if mesh:
                mesh.close()
            if self._landmarker:
                self._landmarker.close()

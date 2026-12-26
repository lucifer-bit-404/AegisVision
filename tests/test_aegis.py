"""Unit and integration smoke tests for AegisVision."""
import json
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cloud_sync
import config
from detector import Detector, Observation
from logger import AuditLog
from main import State, ThreatEngine


class ThreatEngineTests(unittest.TestCase):
    def test_bystander_warning_then_locked_then_cooldown_unlock(self):
        eng = ThreatEngine()
        t = 100.0
        # Safe frame
        obs = Observation(1, primary_present=True, bystander_facing=False, phone=False)
        self.assertEqual(eng.step(obs, t), State.SAFE)

        # Frame 1 with bystander -> WARNING (since CONFIRM_FRAMES >= 2)
        obs_b = Observation(2, primary_present=True, bystander_facing=True, phone=False)
        self.assertEqual(eng.step(obs_b, t + 0.1), State.WARNING)

        # Subsequent threat frames -> LOCKED
        for k in range(2, config.CONFIRM_FRAMES + 1):
            st = eng.step(obs_b, t + 0.1 * k)
        self.assertEqual(st, State.LOCKED)
        self.assertEqual(eng.reason, "bystander")

        # Threat clears, but requires primary_present for COOLDOWN_S
        obs_clear = Observation(10, primary_present=True, bystander_facing=False, phone=False)
        self.assertEqual(eng.step(obs_clear, t + 1.0), State.LOCKED)
        self.assertEqual(eng.step(obs_clear, t + 1.0 + config.COOLDOWN_S + 0.1), State.SAFE)

    def test_user_away_locks_after_timeout(self):
        eng = ThreatEngine()
        obs_away = Observation(1, primary_present=False, bystander_facing=False, phone=False)
        self.assertEqual(eng.step(obs_away, 10.0), State.SAFE)
        self.assertEqual(eng.step(obs_away, 10.0 + config.AWAY_LOCK_S + 0.1), State.LOCKED)
        self.assertEqual(eng.reason, "user away")


class AuditLogThreadSafetyTests(unittest.TestCase):
    def test_concurrent_record_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            audit = AuditLog(db_path=db_path)
            try:
                errors = []

                def worker(idx):
                    try:
                        audit.record(f"bystander-{idx}")
                    except Exception as exc:
                        errors.append(exc)

                threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
                for th in threads:
                    th.start()
                for th in threads:
                    th.join()
                self.assertEqual(errors, [])
                self.assertEqual(audit.count(), 6)
                items = list(audit.events(limit=10))
                self.assertEqual(len(items), 6)
            finally:
                audit.close()


class DetectorModelTests(unittest.TestCase):
    def test_detector_loads_face_and_phone_models_and_analyzes_frame(self):
        det = Detector()
        det.cv2 = cv2
        det.np = np
        import mediapipe as mp
        det.mp = mp
        det._load_phone_model()
        mesh = det._load_face_model()
        try:
            blank = np.zeros((480, 640, 3), dtype=np.uint8)
            obs = det._analyse(mesh, blank, seq=1)
            self.assertFalse(obs.primary_present)
            self.assertFalse(obs.bystander_facing)
            self.assertFalse(obs.phone)
        finally:
            if mesh:
                mesh.close()
            if det._landmarker:
                det._landmarker.close()


class CloudSyncTests(unittest.TestCase):
    def test_push_alert_handles_http_200(self):
        fake_resp = mock.MagicMock()
        fake_resp.status = 200
        fake_resp.__enter__.return_value = fake_resp
        with mock.patch("urllib.request.urlopen", return_value=fake_resp) as m:
            ok = cloud_sync.push_alert("bystander", "LOCKED", device_id="test-dev")
            self.assertTrue(ok)
            req = m.call_args[0][0]
            self.assertEqual(req.full_url, config.CLOUD_API_URL)
            body = json.loads(req.data.decode("utf-8"))
            self.assertEqual(body["threat_type"], "bystander")
            self.assertEqual(body["state"], "LOCKED")


if __name__ == "__main__":
    unittest.main()

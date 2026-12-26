"""Tunables. Every number is a PROTOTYPE ASSUMPTION, not a benchmarked result.
Calibrate in the demo room."""
import sys
from pathlib import Path

# Supports both source runs (`python main.py`) and future PyInstaller `.exe` bundles.
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else BASE_DIR

# Camera (Try 1280x720, fallback to 640x480)
FRAME_W, FRAME_H = 1280, 720

# Faces (Optimized for close-up landmarks + distant face detection)
MAX_FACES = 6
MIN_DETECTION_CONF = 0.3      # Lowered confidence to detect farther background faces
YAW_LIMIT_DEG = 45.0          # Head pose limits for screen-facing check
PITCH_LIMIT_DEG = 35.0
PRIMARY_MIN_WIDTH = 0.12      # primary face must span >= 12% of frame width
PRIMARY_MAX_JUMP = 0.30       # max movement between frames to stay "primary"
PRIMARY_REACQUIRE_S = 2.0     # wait before another face can become primary

# State machine
CONFIRM_FRAMES = 2            # consecutive threat frames before locking
COOLDOWN_S = 2.0              # continuous clear time before unlocking
AWAY_LOCK_S = 10.0            # lock if primary is absent/looking away this long; 0 disables
SNOOZE_S = 10.0               # pause after the clear hotkey

# Phone check (optional)
PHONE_ENABLED = True
PHONE_WEIGHTS = BASE_DIR / "yolov8n.pt"
PHONE_CONF = 0.25
PHONE_EVERY_N = 3
PHONE_CONFIRM_HITS = 2

# Overlay: "stealth" (solid dark) or "blur" (blurred still of the screen)
OVERLAY_MODE = "blur"
BLUR_RADIUS = 18

# Logging
DB_PATH = APP_DIR / "data" / "aegis_logs.db"
KEY_PATH = Path.home() / ".aegisvision" / "fernet.key"   # outside the repo
SAVE_SNAPSHOTS = False        # opt in: this photographs other people

# Serverpod Cloud Companion Sync (non-sensitive metadata only)
CLOUD_SYNC_ENABLED = True
CLOUD_DASHBOARD_URL = "https://aegisvision.serverpod.space/"
CLOUD_API_URL = "https://aegisvision.serverpod.space/api/alerts"
CLOUD_TIMEOUT_S = 3.0

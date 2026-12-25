"""Tunables. Every number is a PROTOTYPE ASSUMPTION, not a benchmarked result.
Calibrate in the demo room."""
import sys
from pathlib import Path

# Supports both source runs (`python main.py`) and future PyInstaller `.exe` bundles.
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else BASE_DIR

# Camera
FRAME_W, FRAME_H = 640, 480

# Faces
MAX_FACES = 6
MIN_DETECTION_CONF = 0.4
YAW_LIMIT_DEG = 38.0          # head turned less than this = "facing the screen" (head pose, not eye gaze)
PITCH_LIMIT_DEG = 30.0
PRIMARY_MIN_WIDTH = 0.12      # primary face must span >= 12% of frame width (arm's length)
PRIMARY_MAX_JUMP = 0.30       # max movement between frames (fraction of width) to stay "primary"
PRIMARY_REACQUIRE_S = 2.0     # wait before another face can become primary

# State machine
CONFIRM_FRAMES = 2            # consecutive threat frames before LOCKED
COOLDOWN_S = 2.0              # continuous clear time before unlocking
AWAY_LOCK_S = 10.0            # lock if primary is absent/looking away this long; 0 disables
SNOOZE_S = 10.0               # pause after the clear hotkey

# Phone check (optional)
PHONE_ENABLED = True
PHONE_WEIGHTS = BASE_DIR / "yolov8n.pt"
PHONE_CONF = 0.35
PHONE_EVERY_N = 4
PHONE_CONFIRM_HITS = 2        # consecutive sampled hits, so one bad box cannot lock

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

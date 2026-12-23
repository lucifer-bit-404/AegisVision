"""Tunables. Every number is a PROTOTYPE ASSUMPTION, not a benchmarked result.
Calibrate in the demo room."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Camera
FRAME_W, FRAME_H = 640, 480

# Faces
MAX_FACES = 4
MIN_DETECTION_CONF = 0.5
YAW_LIMIT_DEG = 30.0          # head turned less than this = "facing the screen" (head pose, not eye gaze)
PITCH_LIMIT_DEG = 25.0
PRIMARY_MIN_WIDTH = 0.15      # primary face must span >= 15% of frame width (arm's length)
PRIMARY_MAX_JUMP = 0.25       # max movement between frames (fraction of width) to stay "primary"
PRIMARY_REACQUIRE_S = 2.0     # wait before another face can become primary

# State machine
CONFIRM_FRAMES = 3            # consecutive threat frames before LOCKED
COOLDOWN_S = 2.0              # continuous clear time before unlocking
AWAY_LOCK_S = 10.0            # lock if primary is absent/looking away this long; 0 disables
SNOOZE_S = 10.0               # pause after the clear hotkey

# Phone check (optional)
PHONE_ENABLED = True
PHONE_WEIGHTS = BASE_DIR / "yolov8n.pt"
PHONE_CONF = 0.50
PHONE_EVERY_N = 5
PHONE_CONFIRM_HITS = 2        # consecutive sampled hits, so one bad box cannot lock

# Overlay: "stealth" (solid dark) or "blur" (blurred still of the screen)
OVERLAY_MODE = "blur"
BLUR_RADIUS = 18

# Logging
DB_PATH = BASE_DIR / "data" / "aegis_logs.db"
KEY_PATH = Path.home() / ".aegisvision" / "fernet.key"   # outside the repo
SAVE_SNAPSHOTS = False        # opt in: this photographs other people

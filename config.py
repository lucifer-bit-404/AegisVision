"""Tunables. Every number is a PROTOTYPE ASSUMPTION, not a benchmarked result.
Calibrate in the demo room."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Camera
FRAME_W, FRAME_H = 640, 480

# Faces (Optimized for multi-face, dim lighting, tilted / background faces)
MAX_FACES = 10
MIN_DETECTION_CONF = 0.3      # Lowered confidence to detect small/dim background faces
YAW_LIMIT_DEG = 50.0          # Widened head-pose limit for tilted or side-facing bystanders
PITCH_LIMIT_DEG = 40.0
PRIMARY_MIN_WIDTH = 0.12      # primary face must span >= 12% of frame width
PRIMARY_MAX_JUMP = 0.30       # max movement between frames to stay "primary"
PRIMARY_REACQUIRE_S = 2.0     # wait before another face can become primary

# State machine
CONFIRM_FRAMES = 2            # consecutive threat frames before locking (fast reaction)
COOLDOWN_S = 2.0              # continuous clear time before unlocking
AWAY_LOCK_S = 10.0            # lock if primary is absent/looking away this long; 0 disables
SNOOZE_S = 10.0               # pause after the clear hotkey

# Phone check (optional)
PHONE_ENABLED = True
PHONE_WEIGHTS = BASE_DIR / "yolov8n.pt"
PHONE_CONF = 0.25             # Lowered confidence for small or dim smartphones
PHONE_EVERY_N = 3             # Sample more frequently
PHONE_CONFIRM_HITS = 2        # consecutive sampled hits

# Overlay: "stealth" (solid dark) or "blur" (blurred still of the screen)
OVERLAY_MODE = "blur"
BLUR_RADIUS = 18

# Logging
DB_PATH = BASE_DIR / "data" / "aegis_logs.db"
KEY_PATH = Path.home() / ".aegisvision" / "fernet.key"   # outside the repo
SAVE_SNAPSHOTS = False        # opt in: this photographs other people

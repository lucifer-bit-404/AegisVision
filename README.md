# AegisVision (MVP core engine)
Offline shoulder-surfing shield. Author: Rohan Pradhan (EchoVerse 2026).

## Setup (Windows PowerShell, inside this folder)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt
```
Calling `.venv\Scripts\python` directly avoids activation-policy errors.

## Run
```powershell
.venv\Scripts\python main.py --dry-run --debug   # tune first: no overlay, no log
.venv\Scripts\python main.py --debug
.venv\Scripts\python main.py --camera 0
.venv\Scripts\python logger.py                   # list logged events
```
Hotkeys: Ctrl+Alt+U clear (10 s snooze), Ctrl+Alt+P pause, Ctrl+Alt+Q quit.

## Phone check (optional)
```powershell
.venv\Scripts\python -m pip install ultralytics "opencv-python==4.11.0.86" "numpy<2"
.venv\Scripts\python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```
The second line needs internet once. Keep `yolov8n.pt` in this folder. Ultralytics is AGPL-3.0:
check its terms before publishing or selling.

## Smoke test
1. Start `--dry-run --debug`: you are labelled USER, state stays SAFE.
2. A second person stands behind and looks: WARNING -> LOCKED. They turn away: SAFE after ~2 s.
3. Run without `--dry-run`: overlay appears; Ctrl+Alt+U clears it.
4. Leave the frame for 10 s: locks ("user away"). Return: unlocks.
5. Turn Wi-Fi off, repeat step 2, then run `logger.py` and check the events.

## Troubleshooting
- Camera will not open: close Teams/Zoom; Settings > Privacy & security > Camera >
  allow desktop apps; try `--camera 1`; check the laptop's camera shutter.
- `mediapipe has no attribute solutions`: wrong version; recreate the venv.
- No mediapipe wheel: use 64-bit Python 3.10-3.12.
- DLL load failed: install the Microsoft Visual C++ x64 Redistributable.
- MediaPipe cannot find model files: move the project to a path with only English characters.
- Far faces missed: Face Mesh is tuned for near faces; demo with the judge about 1 m away.
- False "away" locks: raise `AWAY_LOCK_S` or set it to 0.

## Limits
- No identity check: whoever sits close and central counts as the user.
- Head pose, not eye gaze. Thresholds are untuned assumptions.
- Blur is a still of the primary monitor, covering the whole screen (no per-window masking).
- Any detected phone counts, including your own.
- The key is stored on the same laptop: it protects a copied database, not a compromised account.

"""Tkinter privacy shield, desktop status pill, and Windows global hotkeys."""
import ctypes
import logging
import os
import tkinter as tk
import webbrowser

import config

log = logging.getLogger("overlay")

# Ctrl+Alt+<key>
HOTKEYS = {"clear": ord("U"), "pause": ord("P"), "quit": ord("Q")}


def make_root():
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # correct size on scaled displays
        except Exception:
            pass
    root = tk.Tk()
    root.withdraw()
    return root


class Hotkeys:
    """Polled, so they work even when the overlay does not have keyboard focus."""
    def __init__(self):
        self._down = set()

    def poll(self):
        if os.name != "nt":
            return []
        key = ctypes.windll.user32.GetAsyncKeyState
        mods = key(0x11) & 0x8000 and key(0x12) & 0x8000
        down = {name for name, vk in HOTKEYS.items() if mods and key(vk) & 0x8000}
        pressed, self._down = down - self._down, down
        return list(pressed)


class Shield:
    def __init__(self, root, on_clear):
        self.root, self.on_clear = root, on_clear
        self.window = None
        self._photo = None
        self._label = None

    def _blurred_screen(self):
        try:
            from PIL import ImageFilter, ImageGrab, ImageTk
            try:
                shot = ImageGrab.grab(all_screens=True)
            except TypeError:
                shot = ImageGrab.grab()
            shot = shot.filter(ImageFilter.GaussianBlur(config.BLUR_RADIUS))
            return ImageTk.PhotoImage(shot)     # held in memory only, never saved
        except Exception as exc:
            log.warning("Blur failed, using stealth mode: %s", exc)
            return None

    def _banner_text(self, reason):
        label = (reason or "threat detected").upper()
        return (
            "AEGISVISION PRIVACY SHIELD ACTIVE\n"
            f"Threat Detected: {label}\n\n"
            "Press Ctrl+Alt+U or Esc to unlock"
        )

    def show(self, reason):
        if self.window:
            if self._label:
                try:
                    self._label.config(text=self._banner_text(reason))
                except tk.TclError:
                    pass
            return
        try:
            self._photo = self._blurred_screen() if config.OVERLAY_MODE == "blur" else None
            win = tk.Toplevel(self.root, bg="#0b0f17")
            win.overrideredirect(True)
            win.update_idletasks()
            # Virtual root bounds cover all connected monitors
            w, h = win.winfo_vrootwidth(), win.winfo_vrootheight()
            x, y = win.winfo_vrootx(), win.winfo_vrooty()
            win.geometry(f"{w}x{h}+{x}+{y}")
            win.attributes("-topmost", True)
            if self._photo:
                tk.Label(win, image=self._photo, bd=0).place(x=0, y=0)
            card = tk.Frame(win, bg="#0f172a", highlightbackground="#38bdf8", highlightthickness=2)
            card.place(relx=0.5, rely=0.5, anchor="center")
            self._label = tk.Label(
                card,
                text=self._banner_text(reason),
                fg="#f8fafc",
                bg="#0f172a",
                font=("Segoe UI", 18, "bold"),
                padx=36,
                pady=18,
                justify="center",
            )
            self._label.pack()
            tk.Button(
                card,
                text="Unlock Now (Ctrl+Alt+U)",
                command=self.on_clear,
                fg="#0b0f17",
                bg="#38bdf8",
                activebackground="#0ea5e9",
                font=("Segoe UI", 11, "bold"),
                bd=0,
                padx=18,
                pady=8,
                cursor="hand2",
            ).pack(pady=(0, 20))
            win.bind("<Escape>", lambda _e: self.on_clear())
            win.lift()
            win.focus_force()
            self.window = win
        except tk.TclError as exc:
            log.error("Could not show overlay: %s", exc)

    def hide(self):
        if self.window:
            self.window.destroy()
        self.window = self._photo = self._label = None


class StatusHUD:
    """Floating desktop status pill for quick Pause/Cloud access during live use."""

    _STYLES = {
        "SAFE": ("#10b981", "SAFE"),
        "WARNING": ("#f59e0b", "WARNING"),
        "LOCKED": ("#ef4444", "LOCKED"),
        "PAUSED": ("#64748b", "PAUSED"),
        "SNOOZED": ("#38bdf8", "SNOOZED"),
    }

    def __init__(self, root, on_pause, on_quit):
        self.root = root
        self.win = None
        self._dot = None
        self._text = None
        self._pause_btn = None
        if root is None:
            return
        try:
            win = tk.Toplevel(root, bg="#0f172a")
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            win.configure(highlightbackground="#334155", highlightthickness=1)

            row = tk.Frame(win, bg="#0f172a", padx=10, pady=6)
            row.pack()
            self._dot = tk.Label(row, text="●", fg="#10b981", bg="#0f172a", font=("Segoe UI", 11, "bold"))
            self._dot.pack(side="left")
            self._text = tk.Label(row, text="AegisVision: SAFE", fg="#f8fafc", bg="#0f172a",
                                  font=("Segoe UI", 9, "bold"), padx=6)
            self._text.pack(side="left")

            self._pause_btn = tk.Button(
                row, text="Pause", command=on_pause, fg="#e2e8f0", bg="#1e293b",
                bd=0, padx=8, pady=2, font=("Segoe UI", 8, "bold"), cursor="hand2",
            )
            self._pause_btn.pack(side="left", padx=(4, 4))

            tk.Button(
                row, text="Cloud", command=lambda: webbrowser.open(config.CLOUD_DASHBOARD_URL),
                fg="#0b0f17", bg="#38bdf8", bd=0, padx=8, pady=2,
                font=("Segoe UI", 8, "bold"), cursor="hand2",
            ).pack(side="left", padx=(0, 4))

            tk.Button(
                row, text="×", command=on_quit, fg="#94a3b8", bg="#0f172a",
                bd=0, padx=4, pady=1, font=("Segoe UI", 10, "bold"), cursor="hand2",
            ).pack(side="left")

            win.update_idletasks()
            sw = win.winfo_screenwidth()
            ww = win.winfo_reqwidth()
            win.geometry(f"+{max(sw - ww - 18, 0)}+18")
            self.win = win
        except tk.TclError as exc:
            log.debug("StatusHUD disabled: %s", exc)

    def update_state(self, status):
        if not self.win:
            return
        color, label = self._STYLES.get(status, ("#38bdf8", status))
        try:
            self._dot.config(fg=color)
            self._text.config(text=f"AegisVision: {label}")
            self._pause_btn.config(text="Resume" if status == "PAUSED" else "Pause")
        except tk.TclError:
            pass

    def set_visible(self, visible):
        if not self.win:
            return
        try:
            if visible:
                self.win.deiconify()
                self.win.lift()
            else:
                self.win.withdraw()
        except tk.TclError:
            pass

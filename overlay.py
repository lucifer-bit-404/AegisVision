"""Tkinter privacy shield and Windows global hotkeys (no extra GUI packages)."""
import ctypes
import logging
import os
import tkinter as tk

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

    def show(self, reason):
        if self.window:
            return
        try:
            self._photo = self._blurred_screen() if config.OVERLAY_MODE == "blur" else None
            win = tk.Toplevel(self.root, bg="#0b0f14")
            win.overrideredirect(True)
            win.update_idletasks()
            # Virtual root bounds cover all connected monitors
            w, h = win.winfo_vrootwidth(), win.winfo_vrootheight()
            x, y = win.winfo_vrootx(), win.winfo_vrooty()
            win.geometry(f"{w}x{h}+{x}+{y}")
            win.attributes("-topmost", True)
            if self._photo:
                tk.Label(win, image=self._photo, bd=0).place(x=0, y=0)
            tk.Label(win, text=f"Privacy Shield Active ({reason})\nCtrl+Alt+U to clear",
                     fg="white", bg="#0b0f14", font=("Segoe UI", 20), padx=30, pady=20
                     ).place(relx=0.5, rely=0.5, anchor="center")
            win.bind("<Escape>", lambda _e: self.on_clear())
            win.lift()
            win.focus_force()
            self.window = win
        except tk.TclError as exc:
            log.error("Could not show overlay: %s", exc)

    def hide(self):
        if self.window:
            self.window.destroy()
        self.window = self._photo = None

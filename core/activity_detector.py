"""Foreground app detection through Windows events (no polling, nothing saved)."""
import ctypes
import json
import os
import sys
from ctypes import wintypes
from pathlib import Path
from typing import Callable

import psutil

PREFS = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TeddyBird" / "preferences.json"
EVENT_SYSTEM_FOREGROUND = 3


def load_enabled(path: Path = PREFS) -> bool:
    try:
        return json.loads(path.read_text(encoding="utf-8"))["activity"] is not False
    except FileNotFoundError:
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False  # unreadable preference: choose privacy


def save_enabled(enabled: bool, path: Path = PREFS) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"activity": enabled}), encoding="utf-8")


class ActivityDetector:
    """Remembers the current app. Call start() from the Qt (GUI) thread."""

    def __init__(self) -> None:
        self.current: tuple[str, str] | None = None  # (process name, window title)
        self._hook = None
        if sys.platform != "win32":
            return
        self._user32 = ctypes.WinDLL("user32")
        callback_type = ctypes.WINFUNCTYPE(
            None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND,
            wintypes.LONG, wintypes.LONG, wintypes.DWORD, wintypes.DWORD)
        self._callback = callback_type(lambda _h, _e, hwnd, *_: self._update(hwnd))
        self._user32.SetWinEventHook.restype = wintypes.HANDLE
        self._user32.SetWinEventHook.argtypes = [
            wintypes.DWORD, wintypes.DWORD, wintypes.HMODULE, callback_type,
            wintypes.DWORD, wintypes.DWORD, wintypes.DWORD]
        self._user32.UnhookWinEvent.argtypes = [wintypes.HANDLE]
        self._user32.GetForegroundWindow.restype = wintypes.HWND
        self._user32.GetWindowThreadProcessId.argtypes = [
            wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        self._user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]

    def start(self) -> None:
        if sys.platform != "win32" or self._hook:
            return
        self._hook = self._user32.SetWinEventHook(
            EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, None, self._callback, 0, 0, 0)
        self._update(self._user32.GetForegroundWindow())

    def stop(self) -> None:
        if self._hook:
            self._user32.UnhookWinEvent(self._hook)
            self._hook = None
        self.current = None

    def _update(self, hwnd) -> None:
        pid = wintypes.DWORD()
        self._user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        title = ctypes.create_unicode_buffer(256)
        self._user32.GetWindowTextW(hwnd, title, 256)
        self.remember(pid.value, title.value)

    def remember(self, pid: int, title: str) -> None:
        if pid in (0, os.getpid()):  # clicking TiNo must not replace your app
            return
        try:
            self.current = (psutil.Process(pid).name(), title)
        except psutil.Error:
            self.current = None

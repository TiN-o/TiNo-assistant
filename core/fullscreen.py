"""Is a full-screen app or presentation covering TiNo's monitor? (Windows only)"""
import ctypes
import os
import sys
from ctypes import wintypes

SHELL_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd"}
WS_CAPTION = 0x00C00000


def covers(window: tuple, monitor: tuple) -> bool:
    """Rectangles are (left, top, right, bottom)."""
    return (window[0] <= monitor[0] and window[1] <= monitor[1]
            and window[2] >= monitor[2] and window[3] >= monitor[3])


class _MonitorInfo(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("monitor", wintypes.RECT),
                ("work", wintypes.RECT), ("flags", wintypes.DWORD)]


if sys.platform == "win32":
    user32 = ctypes.WinDLL("user32")
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.MonitorFromWindow.restype = wintypes.HANDLE
    user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    user32.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(_MonitorInfo)]
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.IsZoomed.argtypes = [wintypes.HWND]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]


def is_fullscreen(own_window: int) -> bool:
    if sys.platform != "win32":
        return False
    state = ctypes.c_int()
    if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state)) == 0:
        if state.value in (3, 4):  # full-screen game, or presentation mode
            return True
    window = user32.GetForegroundWindow()
    if not window:
        return False
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(window, ctypes.byref(pid))
    name = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(window, name, 64)
    if pid.value == os.getpid() or name.value in SHELL_CLASSES:
        return False
    # A maximised window with a title bar is not full screen
    if user32.IsZoomed(window) and user32.GetWindowLongW(window, -16) & WS_CAPTION == WS_CAPTION:
        return False
    monitor = user32.MonitorFromWindow(window, 2)
    if monitor != user32.MonitorFromWindow(own_window, 2):
        return False
    info = _MonitorInfo(size=ctypes.sizeof(_MonitorInfo))
    rect = wintypes.RECT()
    if not (user32.GetMonitorInfoW(monitor, ctypes.byref(info))
            and user32.GetWindowRect(window, ctypes.byref(rect))):
        return False
    m = info.monitor
    return covers((rect.left, rect.top, rect.right, rect.bottom),
                  (m.left, m.top, m.right, m.bottom))

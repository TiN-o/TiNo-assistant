"""Start TiNo when the user signs in (current user only, Windows)."""
import os
import sys
from pathlib import Path

KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
NAME = "TiNo"
SHORTCUT = (Path(os.environ.get("APPDATA", Path.home()))
            / "Microsoft/Windows/Start Menu/Programs/Startup/TeddyBird.lnk")


def command() -> str:
    if getattr(sys, "frozen", False):  # packaged as TiNo.exe
         return f'"{sys.executable}" --startup'
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    main = Path(__file__).resolve().parent.parent / "main.py"
    return f'"{pythonw}" "{main}" --startup'


def is_enabled() -> bool:
    if sys.platform != "win32":
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            winreg.QueryValueEx(key, NAME)
        return True
    except OSError:
        return SHORTCUT.exists()


def set_enabled(enabled: bool) -> None:
    if sys.platform != "win32":
        return
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as key:
        if enabled:
            winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ, command())
        else:
            try:
                winreg.DeleteValue(key, NAME)
            except FileNotFoundError:
                pass
    SHORTCUT.unlink(missing_ok=True)  # replaces any older shortcut

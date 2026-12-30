"""System readings and alert rules. No Qt code here, so it is easy to test."""
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

import psutil

DEFAULTS = {"cpu": 85, "cpu_seconds": 30, "memory": 85, "disk": 90,
            "battery": 20, "cooldown_seconds": 600,
            "break_minutes": 0, "hide_fullscreen": 1}
SETTINGS = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TeddyBird" / "settings.json"


def save_limits(changes: dict, path: Path = SETTINGS) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps({**load_limits(path), **changes}, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def load_limits(path: Path = SETTINGS) -> dict:
    """Defaults, overridden by any valid numbers in the user's settings file."""
    try:
        user = json.loads(path.read_text(encoding="utf-8-sig"))
        valid = {k: v for k, v in user.items()
                 if k in DEFAULTS and isinstance(v, (int, float))}
    except (OSError, ValueError, AttributeError):
        valid = {}
    return {**DEFAULTS, **valid}


@dataclass
class Reading:
    cpu: float
    memory: float
    disk: float
    battery: float | None = None  # None on machines without a battery
    plugged: bool = True


def read_system() -> Reading:
    drive = os.environ.get("SystemDrive", "") + os.sep
    battery = psutil.sensors_battery()
    return Reading(
        cpu=psutil.cpu_percent(interval=None),  # average since the previous call
        memory=psutil.virtual_memory().percent,
        disk=psutil.disk_usage(drive).percent,
        battery=battery.percent if battery else None,
        plugged=bool(battery.power_plugged) if battery else True,
    )


class Alert:
    """Fires once per episode: re-arms after recovery, never within the cooldown."""

    def __init__(self, hold: float, cooldown: float, margin: float = 5) -> None:
        self.hold, self.cooldown, self.margin = hold, cooldown, margin
        self.since: float | None = None
        self.last = float("-inf")
        self.active = False

    def check(self, excess: float, now: float) -> bool:
        """excess is how far the reading is past its limit (above 0 is bad)."""
        if excess <= 0:
            self.since = None
            if excess <= -self.margin:
                self.active = False
            return False
        if self.since is None:
            self.since = now
        if self.active or now - self.since < self.hold or now - self.last < self.cooldown:
            return False
        self.active, self.last = True, now
        return True


class Monitor:
    def __init__(self, limits: dict) -> None:
        self.limits = limits
        wait = limits["cooldown_seconds"]
        self.alerts = {name: Alert(limits["cpu_seconds"] if name == "cpu" else 0, wait)
                       for name in ("cpu", "memory", "disk", "battery")}

    def check(self, r: Reading, now: float | None = None) -> list[str]:
        now = time.monotonic() if now is None else now
        lim = self.limits
        low = -100.0  # no battery, or charging: counts as recovered
        if r.battery is not None and not r.plugged:
            low = lim["battery"] - r.battery
        checks = {
            "cpu": (r.cpu - lim["cpu"], f"I'm seeing high CPU use: {r.cpu:.0f}%."),
            "memory": (r.memory - lim["memory"], f"Memory is getting full: {r.memory:.0f}%."),
            "disk": (r.disk - lim["disk"], f"Your disk is nearly full: {r.disk:.0f}%."),
            "battery": (low, f"Battery is low: {r.battery or 0:.0f}%. Please plug in."),
        }
        return [text for name, (excess, text) in checks.items()
                if self.alerts[name].check(excess, now)]


def summary(r: Reading) -> str:
    lines = [f"CPU: {r.cpu:.0f}%", f"Memory: {r.memory:.0f}%", f"Disk: {r.disk:.0f}%"]
    if r.battery is not None:
        lines.append(f"Battery: {r.battery:.0f}% ({'plugged in' if r.plugged else 'on battery'})")
    return "\n".join(lines)

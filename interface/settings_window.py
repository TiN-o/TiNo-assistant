"""The Settings window."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QFormLayout, QSpinBox

from core import startup


class SettingsDialog(QDialog):
    def __init__(self, limits: dict) -> None:
        super().__init__(None, Qt.WindowStaysOnTopHint)
        self.setWindowTitle("TiNo settings")
        form = QFormLayout(self)

        def number(key: str, label: str, low: int, high: int, suffix: str) -> QSpinBox:
            box = QSpinBox()
            box.setRange(low, high)
            box.setSuffix(suffix)
            box.setValue(int(limits[key]))
            form.addRow(label, box)
            return box

        self.numbers = {
            "cpu": number("cpu", "Warn when CPU is above", 10, 100, " %"),
            "memory": number("memory", "Warn when memory is above", 10, 100, " %"),
            "disk": number("disk", "Warn when disk is fuller than", 10, 100, " %"),
            "battery": number("battery", "Warn when battery is below", 5, 90, " %"),
            "break_minutes": number("break_minutes", "Remind me to take a break every",
                                    0, 240, " min"),
        }
        self.numbers["break_minutes"].setSpecialValueText("Off")
        self.fullscreen = QCheckBox("Hide TiNo during full-screen apps")
        self.fullscreen.setChecked(bool(limits["hide_fullscreen"]))
        self.startup = QCheckBox("Start TiNo when I sign in to Windows")
        self.startup.setChecked(startup.is_enabled())
        form.addRow(self.fullscreen)
        form.addRow(self.startup)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def values(self) -> dict:
        result = {key: box.value() for key, box in self.numbers.items()}
        result["hide_fullscreen"] = int(self.fullscreen.isChecked())
        return result

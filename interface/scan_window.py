"""Runs the Desktop scan in the background and shows the result."""
from pathlib import Path

from PySide6.QtCore import QObject, QStandardPaths, Qt, QThread, Signal
from PySide6.QtWidgets import QMessageBox

from core.file_organizer import report, scan


class ScanWorker(QThread):
    done = Signal(str)

    def run(self) -> None:
        folder = QStandardPaths.writableLocation(QStandardPaths.DesktopLocation)
        try:
            text = report(scan(Path(folder), self.isInterruptionRequested))
        except OSError as error:
            text = f"I couldn't read your Desktop: {error}"
        self.done.emit(f"{folder}\n\n{text}")


class DesktopScanner(QObject):
    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self.worker = ScanWorker(self)
        self.worker.done.connect(self.show_result)
        self.box = QMessageBox()
        self.box.setWindowTitle("Desktop scan (nothing was changed)")
        self.box.setTextFormat(Qt.PlainText)
        self.box.setWindowModality(Qt.NonModal)

    def start(self) -> None:
        if not self.worker.isRunning():
            self.worker.start()

    def show_result(self, text: str) -> None:
        self.box.setText(text)
        self.box.show()
        self.box.raise_()

    def stop(self) -> None:
        self.worker.requestInterruption()
        self.worker.wait()

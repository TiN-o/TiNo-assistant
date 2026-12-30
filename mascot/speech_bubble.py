"""A small temporary bubble shown beside TiNo."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QLabel, QWidget


class SpeechBubble(QLabel):
    def __init__(self) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_ShowWithoutActivating)  # never steal typing focus
        self.setTextFormat(Qt.PlainText)  # window titles are not markup
        self.setWordWrap(True)
        self.setMaximumWidth(240)
        self.setStyleSheet("background:#fff8dc; color:#3b2a14; border:2px solid #f28c28;"
                           "padding:8px; font-size:13px;")
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.hide)

    def say(self, text: str, anchor: QWidget) -> None:
        self.setText(text)
        self.adjustSize()
        screen = (anchor.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        x = max(screen.left(), min(anchor.x(), screen.right() - self.width()))
        y = anchor.y() - self.height() - 4
        if y < screen.top():
            y = anchor.y() + anchor.height() + 4
        self.move(x, y)
        self.show()
        self.timer.start(8000)

    def mousePressEvent(self, event) -> None:
        self.hide()

"""The floating TiNo window."""
from pathlib import Path

from PySide6.QtCore import QPoint, QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPixmap, QPolygonF
from PySide6.QtWidgets import QMenu, QWidget

SIZE = 128
ASSETS = Path(__file__).resolve().parent.parent / "assets" / "mascot"


def draw_tino(state: str = "idle") -> QPixmap:
    """Use the real artwork if present, otherwise draw a simple placeholder."""
    sleeping = state == "sleeping"
    image = QPixmap(str(ASSETS / f"{state}.png"))
    if not image.isNull():
        return image.scaled(SIZE, SIZE, Qt.KeepAspectRatio, Qt.SmoothTransformation)

    pm = QPixmap(SIZE, SIZE)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)

    def oval(colour: str, x: float, y: float, rx: float, ry: float) -> None:
        p.setBrush(QColor(colour))
        p.drawEllipse(QPointF(x, y), rx, ry)

    oval("#f28c28", 48, 116, 12, 6)   # feet
    oval("#f28c28", 80, 116, 12, 6)
    oval("#ffd43b", 64, 16, 6, 12)    # crest
    oval("#ffd43b", 64, 68, 48, 48)   # body
    oval("#fff1c9", 64, 88, 28, 24)   # belly
    for x in (46, 82):
        if sleeping:
            oval("#5a3418", x, 58, 10, 2)
        else:
            oval("#5a3418", x, 56, 9, 11)
            oval("#ffffff", x + 3, 52, 3, 3)
    p.setBrush(QColor("#f28c28"))
    p.drawPolygon(QPolygonF([QPointF(54, 68), QPointF(74, 68), QPointF(64, 80)]))
    p.end()
    return pm


class TiNo(QWidget):
    """Frameless, transparent, always-on-top, draggable mascot."""

    def __init__(self, menu: QMenu) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(SIZE, SIZE)
        self.menu = menu
        self._drag_offset: QPoint | None = None
        self._asleep = False
        self._revert = QTimer(self, singleShot=True)
        self._revert.timeout.connect(self._rest)
        self._rest()
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.move(area.right() - SIZE - 24, area.bottom() - SIZE - 24)

    def set_sleeping(self, sleeping: bool) -> None:
        self._asleep = sleeping
        self._revert.stop()
        self._rest()

    def react(self, state: str, milliseconds: int = 8000) -> None:
        """Show an expression for a while (0 = until changed). Ignored while asleep."""
        if self._asleep:
            return
        self._revert.stop()
        self._show(state)
        if milliseconds:
            self._revert.start(milliseconds)

    def _rest(self) -> None:
        self._show("sleeping" if self._asleep else "idle")

    def _show(self, state: str) -> None:
        self._pixmap = draw_tino(state)
        self.update()

    def paintEvent(self, event) -> None:
        QPainter(self).drawPixmap(0, 0, self._pixmap)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event) -> None:
        if self._drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self._drag_offset)

    def mouseReleaseEvent(self, event) -> None:
        self._drag_offset = None

    def contextMenuEvent(self, event) -> None:
        self.menu.popup(event.globalPos())

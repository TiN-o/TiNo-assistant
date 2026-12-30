"""TeddyBird entry point."""
import sys

from PySide6.QtCore import QDir, QLockFile
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from mascot.bird import TiNo, draw_tino
from utils.logger import setup_logging


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # hiding TiNo must not quit the app
    log = setup_logging()

    lock = QLockFile(QDir.temp().filePath("teddybird.lock"))
    if not lock.tryLock(100):
        log.info("TeddyBird is already running")
        return 0

    menu = QMenu()
    tino = TiNo(menu)
    visibility = menu.addAction("Hide TiNo")
    sleep = menu.addAction("Sleep")
    sleep.setCheckable(True)
    menu.addSeparator()
    menu.addAction("Quit TeddyBird", app.quit)

    def toggle_visibility() -> None:
        tino.setVisible(not tino.isVisible())
        visibility.setText("Hide TiNo" if tino.isVisible() else "Show TiNo")

    visibility.triggered.connect(toggle_visibility)
    sleep.toggled.connect(tino.set_sleeping)

    tray = QSystemTrayIcon(QIcon(draw_tino(False)), app)
    tray.setToolTip("TeddyBird")
    tray.setContextMenu(menu)
    tray.show()

    tino.show()
    log.info("TeddyBird started")
    code = app.exec()
    log.info("TeddyBird stopped")
    return code


if __name__ == "__main__":
    sys.exit(main())

"""TeddyBird entry point."""
import sys

from PySide6.QtCore import QDir, QLockFile, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from core.system_monitor import Monitor, load_limits, read_system, summary
from mascot.bird import TiNo, draw_tino
from mascot.speech_bubble import SpeechBubble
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
    bubble = SpeechBubble()
    monitor = Monitor(load_limits())
    readings = menu.addAction("Show readings")
    visibility = menu.addAction("Hide TiNo")
    sleep = menu.addAction("Sleep")
    sleep.setCheckable(True)
    menu.addSeparator()
    menu.addAction("Quit TeddyBird", app.quit)

    def toggle_visibility() -> None:
        tino.setVisible(not tino.isVisible())
        bubble.hide()
        visibility.setText("Hide TiNo" if tino.isVisible() else "Show TiNo")

    def say(text: str) -> None:
        if tino.isVisible():
            bubble.say(text, tino)
        else:
            tray.showMessage("TiNo", text)

    timer = QTimer(app)

    def poll() -> None:
        try:
            reading = read_system()
            messages = monitor.check(reading)
        except Exception:  # a failed reading must not stop the mascot
            log.exception("Could not read system status")
            return
        timer.setInterval(5000 if reading.plugged else 15000)
        if messages:
            say("\n".join(messages))

    def set_sleep(asleep: bool) -> None:
        tino.set_sleeping(asleep)
        if asleep:
            timer.stop()
            bubble.hide()
        else:
            timer.start()

    timer.timeout.connect(poll)
    readings.triggered.connect(lambda: say(summary(read_system())))
    visibility.triggered.connect(toggle_visibility)
    sleep.toggled.connect(set_sleep)

    tray = QSystemTrayIcon(QIcon(draw_tino(False)), app)
    tray.setToolTip("TeddyBird")
    tray.setContextMenu(menu)
    tray.show()

    tino.show()
    read_system()  # the first CPU value is meaningless, so discard it
    timer.start(5000)
    log.info("TeddyBird started")
    code = app.exec()
    log.info("TeddyBird stopped")
    return code


if __name__ == "__main__":
    sys.exit(main())

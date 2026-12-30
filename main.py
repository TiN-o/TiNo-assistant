"""TeddyBird entry point."""
import sys

from PySide6.QtCore import QDir, QLockFile, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from core.activity_detector import ActivityDetector, load_enabled, save_enabled
from core.fullscreen import is_fullscreen
from core.system_monitor import Monitor, load_limits, read_system, summary
from interface.scan_window import DesktopScanner
from interface.tidy_window import show_tidy, undo_tidy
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
    detector = ActivityDetector()
    current_app = menu.addAction("Show current app")
    detect = menu.addAction("Detect apps")
    detect.setCheckable(True)
    detect.setChecked(load_enabled())
    scanner = DesktopScanner(app)
    def start_scan() -> None:
        tino.react("working", 0)
        scanner.start()

    scanner.worker.done.connect(lambda _: tino.react("happy", 4000))
    menu.addAction("Scan Desktop", start_scan)
    app.aboutToQuit.connect(scanner.stop)
    tidy_actions = []

    def run_alone(task) -> None:  # one tidy or undo window at a time
        for action in tidy_actions:
            action.setEnabled(False)
        tino.react("working", 0)
        try:
            task()
        finally:
            tino.react("happy", 4000)
            for action in tidy_actions:
                action.setEnabled(True)

    tidy_actions.append(menu.addAction("Tidy Desktop...", lambda: run_alone(show_tidy)))
    tidy_actions.append(menu.addAction("Undo last tidy", lambda: run_alone(undo_tidy)))
    visibility = menu.addAction("Hide TiNo")
    sleep = menu.addAction("Sleep")
    sleep.setCheckable(True)
    menu.addSeparator()
    menu.addAction("Quit TiNo", app.quit)

    wanted = True  # False when the user chose Hide
    stepped_aside = False
    held: list[str] = []  # warnings waiting for full screen to end

    def apply_visibility() -> None:
        tino.setVisible(wanted and not stepped_aside)
        if not tino.isVisible():
            bubble.hide()

    def toggle_visibility() -> None:
        nonlocal wanted
        wanted = not wanted
        visibility.setText("Hide TiNo" if wanted else "Show TiNo")
        apply_visibility()

    def check_fullscreen() -> None:
        nonlocal stepped_aside
        busy = is_fullscreen(int(tino.winId()))
        if busy == stepped_aside:
            return
        stepped_aside = busy
        apply_visibility()
        if not busy and held:
            say("\n".join(held), "alert")
            held.clear()

    screen_timer = QTimer(app)
    screen_timer.timeout.connect(check_fullscreen)

    def say(text: str, mood: str = "thinking") -> None:
        tino.react(mood)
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
            if stepped_aside:
                held.extend(messages)
            else:
                say("\n".join(messages), "alert")

    def set_sleep(asleep: bool) -> None:
        tino.set_sleeping(asleep)
        if asleep:
            timer.stop()
            detector.stop()
            bubble.hide()
        else:
            timer.start()
            if detect.isChecked():
                detector.start()

    def set_detection(enabled: bool) -> None:
        if enabled and not sleep.isChecked():
            detector.start()
        elif not enabled:
            detector.stop()
        try:
            save_enabled(enabled)
        except OSError:
            log.exception("Could not save the app detection setting")

    def show_current_app() -> None:
        if not detect.isChecked():
            say("App detection is off.")
        elif detector.current is None:
            say("I haven't seen an app yet.")
        else:
            name, title = detector.current
            say(f"{name}\n{title[:80]}")

    timer.timeout.connect(poll)
    detect.toggled.connect(set_detection)
    current_app.triggered.connect(show_current_app)
    app.aboutToQuit.connect(detector.stop)
    readings.triggered.connect(lambda: say(summary(read_system())))
    visibility.triggered.connect(toggle_visibility)
    sleep.toggled.connect(set_sleep)

    tray = QSystemTrayIcon(QIcon(draw_tino()), app)
    tray.setToolTip("TiNo")
    tray.setContextMenu(menu)
    tray.show()

    tino.show()
    tino.react("happy", 3000)  # a short hello
    read_system()  # the first CPU value is meaningless, so discard it
    timer.start(5000)
    screen_timer.start(2000)
    if detect.isChecked():
        detector.start()
    log.info("TeddyBird started")
    code = app.exec()
    log.info("TeddyBird stopped")
    return code


if __name__ == "__main__":
    sys.exit(main())

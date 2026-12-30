import os

from core.activity_detector import ActivityDetector, load_enabled, save_enabled


def test_preference(tmp_path):
    path = tmp_path / "preferences.json"
    assert load_enabled(path)
    save_enabled(False, path)
    assert not load_enabled(path)
    path.write_text("broken")
    assert not load_enabled(path)


def test_own_window_is_ignored():
    detector = ActivityDetector()
    detector.remember(os.getppid(), "Editor")
    seen = detector.current
    detector.remember(os.getpid(), "TiNo")
    assert detector.current == seen and seen[1] == "Editor"

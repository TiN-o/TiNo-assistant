from core.fullscreen import covers

SCREEN = (0, 0, 1920, 1080)


def test_covers():
    assert covers((0, 0, 1920, 1080), SCREEN)
    assert covers((-8, -8, 1928, 1088), SCREEN)
    assert not covers((-8, -8, 1928, 1040), SCREEN)  # taskbar still visible
    assert not covers((100, 100, 900, 700), SCREEN)

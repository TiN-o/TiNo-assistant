from core.system_monitor import DEFAULTS, Monitor, Reading, load_limits


def reading(**kw):
    return Reading(**{"cpu": 10, "memory": 50, "disk": 50, **kw})


def test_cpu_must_stay_high():
    m = Monitor(DEFAULTS)
    assert m.check(reading(cpu=95), 0) == []
    assert m.check(reading(cpu=95), 20) == []
    assert len(m.check(reading(cpu=95), 30)) == 1


def test_no_repeat_until_recovery_and_cooldown():
    m = Monitor(DEFAULTS)
    assert m.check(reading(memory=90), 0)
    assert not m.check(reading(memory=90), 700)
    m.check(reading(memory=60), 705)
    assert m.check(reading(memory=90), 710)
    m.check(reading(memory=60), 715)
    assert not m.check(reading(memory=90), 720)


def test_battery_only_warns_when_unplugged():
    m = Monitor(DEFAULTS)
    assert not m.check(reading(battery=10, plugged=True), 0)
    assert m.check(reading(battery=10, plugged=False), 1)


def test_settings_override_and_bad_file(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"memory": 92, "disk": "oops"}')
    assert load_limits(path) == {**DEFAULTS, "memory": 92}
    path.write_text("not json")
    assert load_limits(path) == DEFAULTS


def test_save_keeps_other_settings(tmp_path):
    from core.system_monitor import save_limits

    path = tmp_path / "settings.json"
    path.write_text('{"cooldown_seconds": 99}')
    save_limits({"memory": 91, "break_minutes": 30}, path)
    saved = load_limits(path)
    assert (saved["memory"], saved["break_minutes"], saved["cooldown_seconds"]) == (91, 30, 99)

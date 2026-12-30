from core.tidy import plan, tidy, undo


def make(tmp_path):
    desk = tmp_path / "desk"
    desk.mkdir()
    for name in ("a.txt", "b.png", "c.lnk", "d.unknown"):
        (desk / name).write_text(name)
    return desk, tmp_path / "journal.json"


def test_tidy_then_undo(tmp_path):
    desk, journal = make(tmp_path)
    moves = plan(desk)
    assert moves == [("a.txt", "Documents"), ("b.png", "Images")]
    assert tidy(desk, moves, journal) == (2, [])
    assert (desk / "Documents" / "a.txt").exists()
    assert undo(journal) == (2, [])
    assert (desk / "a.txt").read_text() == "a.txt"
    assert undo(journal) == (0, [])


def test_never_overwrites(tmp_path):
    desk, journal = make(tmp_path)
    (desk / "Documents").mkdir()
    (desk / "Documents" / "a.txt").write_text("keep me")
    count, problems = tidy(desk, plan(desk), journal)
    assert count == 1 and len(problems) == 1
    assert (desk / "Documents" / "a.txt").read_text() == "keep me"
    (desk / "b.png").write_text("new file")
    count, problems = undo(journal)
    assert count == 0 and len(problems) == 1
    assert (desk / "b.png").read_text() == "new file"


def test_rejects_paths_outside_folder(tmp_path):
    desk, journal = make(tmp_path)
    count, problems = tidy(desk, [("../x.txt", "Documents"), ("a.txt", "..")], journal)
    assert count == 0 and len(problems) == 2

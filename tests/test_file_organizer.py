from core.file_organizer import report, scan


def test_scan_counts_and_finds_duplicates(tmp_path):
    (tmp_path / "a.txt").write_text("same")
    (tmp_path / "b.txt").write_text("same")
    (tmp_path / "c.png").write_text("diff")
    (tmp_path / "folder").mkdir()
    (tmp_path / "folder" / "d.txt").write_text("same")
    before = sorted(tmp_path.rglob("*"))

    result = scan(tmp_path)

    assert result.folders == 1
    assert result.types == {"Documents": 2, "Images": 1}
    assert result.duplicates == [["a.txt", "b.txt"]]
    assert "Files: 3" in report(result)
    assert sorted(tmp_path.rglob("*")) == before

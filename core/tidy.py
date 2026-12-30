"""Moves Desktop files into category folders, with an undo record. Never overwrites."""
import json
import os
from pathlib import Path

from core.file_organizer import BY_EXTENSION, CATEGORIES, CLOUD_ONLY, HIDDEN_OR_SYSTEM

JOURNAL = (Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TeddyBird" / "last_tidy.json")
FOLDERS = [name for name in CATEGORIES if name != "Shortcuts"]


def plan(folder: Path) -> list[tuple[str, str]]:
    """(file name, suggested folder) for each file that is safe to move."""
    moves = []
    with os.scandir(folder) as entries:
        for entry in entries:
            try:
                if entry.is_symlink() or not entry.is_file(follow_symlinks=False):
                    continue
                attributes = getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
            except OSError:
                continue
            kind = BY_EXTENSION.get(Path(entry.name).suffix.lower())
            if kind in FOLDERS and not attributes & (HIDDEN_OR_SYSTEM | CLOUD_ONLY):
                moves.append((entry.name, kind))
    return sorted(moves, key=lambda move: (move[1], move[0].lower()))


def _save(journal: Path, folder: Path, moves: list) -> None:
    journal.parent.mkdir(parents=True, exist_ok=True)
    temporary = journal.with_suffix(".tmp")
    temporary.write_text(json.dumps({"folder": str(folder), "moves": moves}), encoding="utf-8")
    os.replace(temporary, journal)


def _safe_move(source: Path, target: Path) -> None:
    if os.path.lexists(target):
        raise FileExistsError("a file with that name is already there")
    if source.is_symlink() or not source.is_file():
        raise FileNotFoundError("the file is no longer there")
    if target.parent.resolve() != target.parent.absolute():
        raise PermissionError("the folder is a link to somewhere else")
    os.rename(source, target)


def tidy(folder: Path, moves: list[tuple[str, str]], journal: Path = JOURNAL) -> tuple[int, list[str]]:
    folder = folder.resolve()
    done, problems = [], []
    for name, kind in moves:
        if kind not in FOLDERS or Path(name).name != name:
            problems.append(f"{name}: not allowed")
            continue
        try:
            (folder / kind).mkdir(exist_ok=True)
            done.append([name, kind])
            try:
                _save(journal, folder, done)  # record first, so a crash can be undone
                _safe_move(folder / name, folder / kind / name)
            except OSError:
                done.pop()
                if done:
                    _save(journal, folder, done)
                raise
        except OSError as error:
            problems.append(f"{name}: {error.strerror or error}")
    return len(done), problems


def undo(journal: Path = JOURNAL) -> tuple[int, list[str]]:
    try:
        data = json.loads(journal.read_text(encoding="utf-8"))
        folder, moves = Path(data["folder"]), data["moves"]
    except (OSError, ValueError, KeyError, TypeError):
        return 0, []
    restored, remaining, problems = 0, [], []
    for name, kind in reversed(moves):
        if kind not in FOLDERS or Path(name).name != name:
            continue
        try:
            _safe_move(folder / kind / name, folder / name)
            restored += 1
        except OSError as error:
            remaining.insert(0, [name, kind])
            problems.append(f"{name}: {error.strerror or error}")
    try:
        _save(journal, folder, remaining)
    except OSError:
        problems.append("I couldn't update the undo record.")
    return restored, problems

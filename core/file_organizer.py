"""Read-only Desktop scan. Nothing here moves, renames or deletes files."""
import hashlib
import os
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

CATEGORIES = {
    "Images": ".png .jpg .jpeg .gif .bmp .webp .svg .heic",
    "Documents": ".pdf .doc .docx .txt .md .rtf .odt .ppt .pptx .xls .xlsx .csv",
    "Videos": ".mp4 .mkv .mov .avi .webm",
    "Audio": ".mp3 .wav .m4a .flac .ogg",
    "Archives": ".zip .rar .7z .tar .gz",
    "Programs": ".exe .msi",
    "Shortcuts": ".lnk .url",
    "Code": ".py .js .html .css .json .java .c .cpp",
}
BY_EXTENSION = {ext: name for name, exts in CATEGORIES.items() for ext in exts.split()}
HIDDEN_OR_SYSTEM = 0x2 | 0x4
CLOUD_ONLY = 0x1000 | 0x40000 | 0x400000  # reading these would download them


@dataclass
class Scan:
    folders: int = 0
    types: Counter = field(default_factory=Counter)
    duplicates: list[list[str]] = field(default_factory=list)
    skipped: int = 0


def _digest(path: str, stop: Callable[[], bool]) -> str | None:
    sha = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(1 << 20):
            if stop():
                return None
            sha.update(chunk)
    return sha.hexdigest()


def scan(folder: Path, stop: Callable[[], bool] = lambda: False) -> Scan:
    """Look at the top level of a folder only."""
    result = Scan()
    by_size = defaultdict(list)
    with os.scandir(folder) as entries:
        for entry in entries:
            try:
                if entry.is_symlink():
                    continue
                info = entry.stat(follow_symlinks=False)
                attributes = getattr(info, "st_file_attributes", 0)
                if attributes & HIDDEN_OR_SYSTEM:
                    continue
                if entry.is_dir(follow_symlinks=False):
                    result.folders += 1
                    continue
                kind = BY_EXTENSION.get(Path(entry.name).suffix.lower(), "Other")
                result.types[kind] += 1
                if attributes & CLOUD_ONLY:
                    result.skipped += 1
                elif info.st_size and kind != "Shortcuts":
                    by_size[info.st_size].append(entry)
            except OSError:
                result.skipped += 1

    for same_size in by_size.values():  # only hash files that could match
        if len(same_size) < 2:
            continue
        by_hash = defaultdict(list)
        for entry in same_size:
            try:
                digest = _digest(entry.path, stop)
            except OSError:
                result.skipped += 1
                continue
            if digest is None:
                return result
            by_hash[digest].append(entry.name)
        result.duplicates += [sorted(names) for names in by_hash.values() if len(names) > 1]
    return result


def report(result: Scan) -> str:
    lines = [f"Files: {sum(result.types.values())}", f"Folders: {result.folders}", ""]
    lines += [f"{name}: {count}" for name, count in result.types.most_common()]
    lines += ["", f"Sets of identical files: {len(result.duplicates)}"]
    lines += ["  " + "  =  ".join(names) for names in result.duplicates[:10]]
    if len(result.duplicates) > 10:
        lines.append(f"  and {len(result.duplicates) - 10} more")
    if result.skipped:
        lines.append(f"Skipped (cloud-only or unreadable): {result.skipped}")
    return "\n".join(lines)

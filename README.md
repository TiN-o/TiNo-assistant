# TiNo

A lightweight, offline desktop companion for Windows 11, built with Python. TiNo is a small yellow chick who floats on your desktop.

## Features
- **Mascot:** draggable, always on top, with six expressions (idle, happy, thinking, sleeping, alert, working).
- **Menus:** right-click TiNo or his tray icon to hide, show, sleep or quit.
- **Performance:** CPU, memory, disk space and battery readings, with warnings when limits are crossed.
- **Current app:** shows the app you were using. Kept in memory only, and can be turned off.
- **Desktop scan:** counts top-level files and folders, groups files by type and lists identical files.
- **Desktop tidy:** previews moves, waits for your confirmation and can undo the last tidy. Nothing is overwritten or deleted.
- **Full screen:** hides during full-screen apps and presentations, holding warnings until you return.
- **Settings:** warning limits, break reminders, full-screen hiding and start with Windows (after a 30-second wait).

## Run (PowerShell, inside the project folder)
First time only:

    python -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt

Then:

    .\.venv\Scripts\python main.py

## Test

    .\.venv\Scripts\python -m pip install pytest
    .\.venv\Scripts\python -m pytest

## Privacy
TiNo has no network code. He takes no screenshots and records no keystrokes. Settings, the log and the tidy undo record stay in `%LOCALAPPDATA%\TeddyBird`. The undo record contains your Desktop folder path and the names of moved files.

## Performance
Measured with TiNo idle, run from source on an 8 GB Windows 11 laptop, before full-screen hiding and settings were added: CPU 0.01%, memory 67.7 MB. Memory limit: 80 MB.

## Known limitations
- Disk reading is space used, not disk activity. No CPU temperature.
- Some built-in Windows apps show as `ApplicationFrameHost.exe`.
- Scan and tidy cover only the top level of the Desktop.
- Undo covers only the most recent tidy.
- TiNo's position is not remembered.
- Moving the project folder breaks start with Windows until you turn it off and on again.

## Future work
- Package as `TiNo.exe` and back it up.
- Test with the internet switched off.

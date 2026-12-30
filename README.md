# TeddyBird

A lightweight, offline desktop companion for Windows 11, featuring TiNo the chick.

## Features (Phase 1)
Floating, draggable mascot; right-click menu; tray icon; hide/show; sleep look; local log.

## Run (PowerShell)
    python -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\python main.py

## Artwork
Add `idle.png` and `sleeping.png` to `assets/mascot/` to replace the drawn placeholder.

## Known limitations
No system monitoring or app detection yet. Position is not remembered.
TiNo does not yet step aside for full-screen apps. Logs: `%LOCALAPPDATA%\TeddyBird`.

## Performance baseline (Phase 1)
Windows 11, 8 GB RAM, TiNo idle for 60 seconds, run from source:
- CPU: 0.00%
- Memory (working set): 59.0 MB

## Performance (Phase 2)
TiNo idle: CPU 0.06%, memory 64.5 MB. Memory limit: 80 MB.
Disk reading is space used, not disk activity.

## Current performance
TiNo idle: CPU 0.01%, memory 67.7 MB. Memory limit: 80 MB.
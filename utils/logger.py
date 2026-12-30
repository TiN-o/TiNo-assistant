"""Local-only logging to %LOCALAPPDATA%\\TeddyBird."""
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging() -> logging.Logger:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TeddyBird"
    logger = logging.getLogger("teddybird")
    logger.setLevel(logging.INFO)
    try:
        base.mkdir(parents=True, exist_ok=True)
        handler: logging.Handler = RotatingFileHandler(
            base / "teddybird.log", maxBytes=500_000, backupCount=2, encoding="utf-8")
    except OSError:
        handler = logging.StreamHandler()  # keep running if the disk is unwritable
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    return logger

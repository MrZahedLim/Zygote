"""Logging helpers – writes setup_report.log alongside the script."""

import logging
import os
from datetime import datetime, timezone

LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "setup_report.log")


def get_logger() -> logging.Logger:
    """Return (or create) the shared Zygote logger."""
    logger = logging.getLogger("zygote")
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)

        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setLevel(logging.DEBUG)

        fmt = logging.Formatter("[%(asctime)s] %(levelname)-8s %(message)s")
        fh.setFormatter(fmt)
        logger.addHandler(fh)

    return logger


def write_header():
    """Write a run-start header into the log file."""
    logger = get_logger()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    logger.info("=" * 60)
    logger.info("Zygote DevOps Installer – run started at %s", now)
    logger.info("=" * 60)

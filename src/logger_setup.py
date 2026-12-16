"""
Modul Konfigurasi Logging (Konsol + File Log)
"""

import logging
import sys
from pathlib import Path


def setup_logger(log_file: Path, name: str = "IoTWebcamDrive") -> logging.Logger:
    """Membuat dan mengonfigurasi logger untuk output konsol dan file."""
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)

        logger.addHandler(stream_handler)
        logger.addHandler(file_handler)

    return logger

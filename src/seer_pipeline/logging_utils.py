
import logging
import os
from logging.handlers import RotatingFileHandler

_configured = False

def _ensure_log_dir(path: str) -> None:
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        # If we can't create the log dir, we will still log to console
        pass

def configure_root_logger() -> None:
    global _configured
    if _configured:
        return

    level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_dir = os.getenv("LOG_DIR", "./logs")
    log_file = os.getenv("LOG_FILE", "seer.log")

    # Console formatter
    console_fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    # File formatter (add process + module for deeper debug)
    file_fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(process)d | %(module)s:%(lineno)d | %(message)s")

    root = logging.getLogger()
    root.setLevel(level)

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(level)
    ch.setFormatter(console_fmt)
    root.addHandler(ch)

    # File handler (rotating)
    try:
        _ensure_log_dir(log_dir)
        fh = RotatingFileHandler(
            filename=os.path.join(log_dir, log_file),
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
            encoding="utf-8"
        )
        fh.setLevel(level)
        fh.setFormatter(file_fmt)
        root.addHandler(fh)
    except Exception:
        # If file handler fails (permissions, disk), continue with console-only
        pass

    _configured = True

def get_logger(name: str) -> logging.Logger:
    configure_root_logger()
    return logging.getLogger(name)

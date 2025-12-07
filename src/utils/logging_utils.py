import logging
import os
from datetime import datetime


def setup_logger(name="exp_logger", log_dir="logs", level=logging.INFO):
    """
    Create and configure a logger that outputs both to file and terminal.

    Args:
        name (str): Logger name.
        log_dir (str): Directory to save logs.
        level: logging level (e.g. logging.INFO)
    
    Returns:
        logging.Logger
    """
    os.makedirs(log_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_path = os.path.join(log_dir, f"{timestamp}.log")

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # avoid duplicated handlers
    if logger.handlers:
        return logger

    # File output
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s"))

    # Console output
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info(f"Logger initialized → {log_path}")
    return logger

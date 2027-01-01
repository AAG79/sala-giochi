"""Logging configuration and crash diagnostics for FallingDyno."""

import logging
import os
import platform
import sys
import threading
from logging.handlers import RotatingFileHandler

LOG_FILE = "fallingdyno.log"
LOGGER_NAME = "FallingDyno"


def setup_logger(log_file: str = LOG_FILE, level: int = logging.INFO) -> logging.Logger:
    """Set up and return the main FallingDyno logger with console and file handlers."""
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)

    # Avoid duplicate handlers if setup_logger is called multiple times
    if logger.hasHandlers():
        for h in logger.handlers:
            h.close()
        logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [%(filename)s:%(lineno)d] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File Handler (5 MB max, keeping 3 backup logs)
    log_path = os.path.abspath(log_file)
    file_handler = RotatingFileHandler(log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Catch unhandled exceptions on main thread
    def handle_uncaught_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            logger.info("KeyboardInterrupt received — exiting.")
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        logger.critical(
            "UNCAUGHT EXCEPTION — GAME CRASH DETECTED!\n"
            "System: %s | Python: %s | Platform: %s",
            sys.platform, sys.version.split()[0], platform.platform(),
            exc_info=(exc_type, exc_value, exc_traceback)
        )
        # Ensure log entries are flushed to disk before exit
        for handler in logger.handlers:
            handler.flush()

    sys.excepthook = handle_uncaught_exception

    # Catch thread exceptions if available
    def handle_thread_exception(args):
        logger.critical(
            "UNCAUGHT THREAD EXCEPTION IN THREAD %s!\n"
            "System: %s | Python: %s",
            args.thread.name if args.thread else "Unknown",
            sys.platform, sys.version.split()[0],
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback)
        )
        for handler in logger.handlers:
            handler.flush()

    if hasattr(threading, "excepthook"):
        threading.excepthook = handle_thread_exception

    logger.info("=" * 60)
    logger.info("FallingDyno Logger Initialized")
    logger.info("Log File: %s", log_path)
    logger.info("Python Version: %s", sys.version.replace("\n", " "))
    logger.info("Platform: %s (%s)", platform.platform(), sys.platform)
    logger.info("=" * 60)

    return logger


def get_logger() -> logging.Logger:
    """Get the FallingDyno logger instance."""
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        return setup_logger()
    return logger

"""Centralized logging configuration."""

import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger("expense_tracker")


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure application logging for structured JSON output."""

    # Create a JSON formatter
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z"
    )

    # Set up the console handler with the JSON formatter
    log_handler = logging.StreamHandler()
    log_handler.setFormatter(formatter)

    # Clear any existing handlers
    root_logger = logging.getLogger()
    root_logger.handlers = []
    
    root_logger.addHandler(log_handler)
    root_logger.setLevel(level)

    # Prevent uvicorn/fastapi from double-logging if they have their own handlers
    for name in ["uvicorn", "uvicorn.access", "fastapi"]:
        l = logging.getLogger(name)
        l.handlers = []
        l.propagate = True

    return logger

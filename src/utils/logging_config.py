"""Logging configuration for SPOT."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Any

import yaml


def setup_logging(
    config_path: str | Path = "config.yaml",
    log_file: str | Path | None = None,
) -> logging.Logger:
    """Setup logging configuration.

    Args:
        config_path: Path to configuration file
        log_file: Override log file path (None = use config)

    Returns:
        Configured logger instance
    """
    with open(config_path) as f:
        config: dict[str, Any] = yaml.safe_load(f)

    logging_config = config.get("logging", {})
    level = logging_config.get("level", "INFO")
    format_str = logging_config.get(
        "format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if log_file is None:
        log_file = logging_config.get("file", "spot.log")

    # Create formatter
    formatter = logging.Formatter(format_str)

    # Setup root logger
    logger = logging.getLogger("spot")
    logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers
    logger.handlers = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Get logger instance.

    Args:
        name: Logger name (None = 'spot' root logger)

    Returns:
        Logger instance
    """
    return logging.getLogger(name or "spot")

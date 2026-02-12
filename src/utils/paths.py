"""Path utilities for SPOT project."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def get_project_paths(config_path: str | Path = "config.yaml") -> dict[str, Path]:
    """Get all project paths from configuration.

    Args:
        config_path: Path to configuration file

    Returns:
        Dictionary of path names to Path objects
    """
    with open(config_path) as f:
        config: dict[str, Any] = yaml.safe_load(f)

    paths_config = config.get("paths", {})
    return {name: Path(path) for name, path in paths_config.items()}


def ensure_directories(config_path: str | Path = "config.yaml") -> None:
    """Create all required directories if they don't exist.

    Args:
        config_path: Path to configuration file
    """
    paths = get_project_paths(config_path)

    for name, path in paths.items():
        path.mkdir(parents=True, exist_ok=True)
        print(f"📁 {name}: {path}")


def get_data_path(
    data_type: str,
    config_path: str | Path = "config.yaml",
) -> Path:
    """Get path for specific data type.

    Args:
        data_type: Type of data ('raw', 'interim', 'processed', etc.)
        config_path: Path to configuration file

    Returns:
        Path object for the data type
    """
    paths = get_project_paths(config_path)
    return paths.get(data_type, Path("data") / data_type)

"""
Config loader for file-organizer.

Priority order (highest to lowest):
  1. Path passed explicitly via --config flag.
  2. organizer_config.json in the current working directory.
  3. Built-in defaults.
"""

import json
from pathlib import Path
from typing import Optional

DEFAULT_CONFIG: dict[str, list[str]] = {
    "Images":    [".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".svg", ".bmp", ".tiff"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".csv", ".md", ".odt"],
    "Videos":    [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "Audio":     [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "Archives":  [".zip", ".rar", ".tar", ".gz", ".7z", ".bz2"],
    "Code":      [".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sh", ".c", ".cpp"],
}

DEFAULT_CONFIG_FILENAME = "organizer_config.json"


def load_config(config_path: Optional[Path] = None) -> dict[str, list[str]]:
    """
    Load category-to-extensions mapping from a JSON config file.
    Falls back to built-in defaults if no config is found.
    """
    path = _resolve_config_path(config_path)

    if path is None:
        return DEFAULT_CONFIG

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in config file '{path}': {e}") from e

    if not isinstance(data, dict):
        raise ValueError(f"Config file '{path}' must be a JSON object (dict), got {type(data).__name__}.")

    # Validate each entry.
    for category, extensions in data.items():
        if not isinstance(extensions, list) or not all(isinstance(e, str) for e in extensions):
            raise ValueError(
                f"Config error: category '{category}' must map to a list of strings."
            )
        # Normalise: ensure every extension starts with a dot and is lowercase.
        data[category] = [
            ext if ext.startswith(".") else f".{ext}"
            for ext in (e.strip().lower() for e in extensions)
        ]

    print(f"  Config loaded from: '{path}'")
    return data


def create_default_config(output_path: Optional[Path] = None) -> Path:
    """Write the built-in default config to a JSON file and return its path."""
    target = output_path or Path.cwd() / DEFAULT_CONFIG_FILENAME
    with open(target, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_CONFIG, f, indent=2)
    return target


def _resolve_config_path(config_path: Optional[Path]) -> Optional[Path]:
    """Return the config file path to use, or None if no file is found."""
    if config_path is not None:
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: '{config_path}'")
        return config_path

    # Auto-discover in the current working directory.
    local = Path.cwd() / DEFAULT_CONFIG_FILENAME
    if local.exists():
        return local

    return None

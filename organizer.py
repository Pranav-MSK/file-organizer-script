import json
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import load_config

# Log file written inside the organized folder to support undo.
UNDO_LOG_FILENAME = ".organizer_log.json"


def get_category(file_path: Path, category_extensions: dict) -> str:
    """Return the category name for a file based on its extension."""
    extension = file_path.suffix.lower()
    for category, extensions in category_extensions.items():
        if extension in extensions:
            return category
    return "Others"


def ensure_category_folder(folder_path: Path, category: str) -> Path:
    """Create a category folder inside the target folder if it does not exist."""
    category_folder = folder_path / category
    category_folder.mkdir(exist_ok=True)
    return category_folder


def resolve_duplicate_name(destination: Path) -> Path:
    """If a file with the same name exists, generate a new name like file_1.txt."""
    counter = 1
    stem = destination.stem
    suffix = destination.suffix
    parent = destination.parent

    new_destination = destination
    while new_destination.exists():
        new_name = f"{stem}_{counter}{suffix}"
        new_destination = parent / new_name
        counter += 1

    return new_destination


def write_undo_log(folder_path: Path, moves: list[dict]) -> Path:
    """Write a JSON log of all moves so they can be reversed with --undo."""
    log_path = folder_path / UNDO_LOG_FILENAME
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "folder": str(folder_path),
        "moves": moves,
    }

    # Append to existing log entries if the file already exists.
    existing: list[dict] = []
    if log_path.exists():
        try:
            with open(log_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                existing = data if isinstance(data, list) else [data]
        except (json.JSONDecodeError, OSError):
            existing = []

    existing.append(log_entry)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2)

    return log_path


def organize_folder(
    folder_path: Path,
    dry_run: bool = False,
    config_path: Optional[Path] = None,
) -> dict:
    """Organize files in the given folder into category subfolders."""
    category_extensions = load_config(config_path)
    summary = defaultdict(int)
    moves: list[dict] = []

    for item in sorted(folder_path.iterdir()):
        if item.is_dir():
            # Skip subdirectories (including previously created category folders).
            continue
        if item.name == UNDO_LOG_FILENAME:
            continue

        category = get_category(item, category_extensions)
        destination_folder = ensure_category_folder(folder_path, category)
        destination_path = destination_folder / item.name

        if destination_path.exists():
            destination_path = resolve_duplicate_name(destination_path)

        if dry_run:
            print(f"  [dry-run] '{item.name}' → '{destination_folder.name}/'")
        else:
            shutil.move(str(item), str(destination_path))
            print(f"  Moved: '{item.name}' → '{destination_folder.name}/'")
            moves.append({"src": str(destination_path), "dst": str(item)})

        summary[category] += 1

    if not dry_run and moves:
        log_path = write_undo_log(folder_path, moves)
        print(f"\n  Undo log saved → '{log_path.name}'")

    return dict(summary)


def undo_last_run(folder_path: Path) -> None:
    """Reverse the most recent organize run using the undo log."""
    log_path = folder_path / UNDO_LOG_FILENAME

    if not log_path.exists():
        print(f"No undo log found in '{folder_path}'. Nothing to undo.")
        return

    with open(log_path, "r", encoding="utf-8") as f:
        entries: list[dict] = json.load(f)

    if not entries:
        print("Undo log is empty. Nothing to undo.")
        return

    last = entries[-1]
    moves: list[dict] = last.get("moves", [])
    timestamp = last.get("timestamp", "unknown time")

    if not moves:
        print("Last run recorded no moves. Nothing to undo.")
        return

    print(f"Undoing run from {timestamp} ({len(moves)} move(s))...\n")

    errors = 0
    for move in reversed(moves):
        src = Path(move["src"])  # where the file currently lives
        dst = Path(move["dst"])  # where it originally came from

        if not src.exists():
            print(f"  [skip] '{src.name}' not found at expected location.")
            errors += 1
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)

        if dst.exists():
            dst = resolve_duplicate_name(dst)

        shutil.move(str(src), str(dst))
        print(f"  Restored: '{src.name}' → '{dst.parent.name or folder_path.name}/'")

    # Remove the last log entry since it has been undone.
    entries.pop()
    if entries:
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2)
    else:
        log_path.unlink()

    # Clean up empty category folders left behind.
    for child in folder_path.iterdir():
        if child.is_dir() and not any(child.iterdir()):
            child.rmdir()

    if errors:
        print(f"\nDone with {errors} skipped file(s).")
    else:
        print("\nUndo complete.")

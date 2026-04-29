import shutil
from collections import defaultdict
from pathlib import Path


# Mapping of file extensions to category folder names.
CATEGORY_EXTENSIONS = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt"],
    "Videos": [".mp4", ".mkv", ".avi"],
    "Audio": [".mp3", ".wav"],
    "Archives": [".zip", ".rar"],
}


def get_category(file_path: Path) -> str:
    """Return the category name for a file based on its extension."""
    extension = file_path.suffix.lower()
    for category, extensions in CATEGORY_EXTENSIONS.items():
        if extension in extensions:
            return category
    return "Others"


def ensure_category_folders(folder_path: Path) -> dict:
    """Create category folders inside the target folder if they do not exist."""
    category_folders = {}
    for category in list(CATEGORY_EXTENSIONS.keys()) + ["Others"]:
        category_folder = folder_path / category
        category_folder.mkdir(exist_ok=True)
        category_folders[category] = category_folder
    return category_folders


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


def organize_folder(folder_path: Path, dry_run: bool = False) -> dict:
    """Organize files in the given folder into category subfolders."""
    category_folders = ensure_category_folders(folder_path)
    summary = defaultdict(int)

    for item in folder_path.iterdir():
        if item.is_dir():
            # Skip category folders and subdirectories.
            continue

        category = get_category(item)
        destination_folder = category_folders[category]
        destination_path = destination_folder / item.name

        if destination_path.exists():
            destination_path = resolve_duplicate_name(destination_path)

        if dry_run:
            print(f"Would move: '{item.name}' -> '{destination_folder.name}/'")
        else:
            shutil.move(str(item), str(destination_path))
            print(f"Moved: '{item.name}' -> '{destination_folder.name}/'")

        summary[category] += 1

    # Ensure all categories are included in the summary.
    for category in category_folders.keys():
        summary.setdefault(category, 0)

    return dict(summary)

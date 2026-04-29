import argparse
from pathlib import Path

from organizer import organize_folder


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Organize files in a folder by file type."
    )
    parser.add_argument(
        "-p",
        "--path",
        type=str,
        help="Path to the folder you want to organize.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the file moves without changing anything.",
    )
    return parser.parse_args()


def main():
    args = parse_arguments()

    if args.path:
        folder = Path(args.path).expanduser().resolve()
    else:
        folder_input = input("Enter the folder path to organize: ")
        folder = Path(folder_input).expanduser().resolve()

    if not folder.exists() or not folder.is_dir():
        print(f"Error: '{folder}' is not a valid folder path.")
        return

    print(f"Organizing folder: {folder}")
    if args.dry_run:
        print("Dry run enabled: no files will be moved.")

    summary = organize_folder(folder, dry_run=args.dry_run)

    print("\nSummary:")
    for category, count in summary.items():
        print(f"  {category}: {count}")

    print("\nDone.")
    if args.dry_run:
        print("This was a dry run. No files were moved.")


if __name__ == "__main__":
    main()

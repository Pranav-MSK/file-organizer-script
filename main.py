import argparse
import sys
from pathlib import Path

from config import create_default_config
from organizer import organize_folder, undo_last_run


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Organize files in a folder by file type.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python main.py --path ~/Downloads
  python main.py --path ~/Downloads --dry-run
  python main.py --path ~/Downloads --config my_config.json
  python main.py --path ~/Downloads --undo
  python main.py --init-config
        """,
    )

    parser.add_argument(
        "-p", "--path",
        type=str,
        help="Path to the folder you want to organize.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the file moves without changing anything.",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help="Reverse the most recent organize run in the given folder.",
    )
    parser.add_argument(
        "--config",
        type=str,
        metavar="CONFIG_FILE",
        help="Path to a custom JSON config file defining categories and extensions.",
    )
    parser.add_argument(
        "--init-config",
        action="store_true",
        help="Write a default organizer_config.json to the current directory and exit.",
    )

    return parser.parse_args()


def resolve_folder(path_arg: str | None) -> Path:
    if path_arg:
        folder = Path(path_arg).expanduser().resolve()
    else:
        folder_input = input("Enter the folder path to organize: ").strip()
        folder = Path(folder_input).expanduser().resolve()

    if not folder.exists() or not folder.is_dir():
        print(f"Error: '{folder}' is not a valid folder path.")
        sys.exit(1)

    return folder


def main():
    args = parse_arguments()

    # --init-config: write a starter config and exit.
    if args.init_config:
        path = create_default_config()
        print(f"Default config written to '{path}'.")
        print("Edit it to customise your categories, then run normally.")
        return

    folder = resolve_folder(args.path)
    config_path = Path(args.config).resolve() if args.config else None

    # --undo: reverse last run.
    if args.undo:
        print(f"Undoing last organize run in: {folder}\n")
        undo_last_run(folder)
        return

    # Normal organize run.
    print(f"\nOrganizing: {folder}")
    if args.dry_run:
        print("(dry-run — nothing will be moved)\n")
    else:
        print()

    summary = organize_folder(folder, dry_run=args.dry_run, config_path=config_path)

    # Print summary, skipping zero-count categories.
    active = {cat: count for cat, count in summary.items() if count > 0}
    print("\nSummary:")
    if active:
        for category, count in active.items():
            label = "file" if count == 1 else "files"
            print(f"  {category}: {count} {label}")
    else:
        print("  No files were moved.")

    total = sum(active.values())
    print(f"\n  Total: {total} file(s) {'would be moved' if args.dry_run else 'moved'}.")

    if args.dry_run:
        print("\nRe-run without --dry-run to apply changes.")


if __name__ == "__main__":
    main()

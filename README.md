# File Organizer

A Python CLI tool that organizes files in a folder by file type — with undo support, custom config, and a full test suite.

## Features

- Organizes files into category subfolders (Images, Documents, Videos, Audio, Archives, Code, Others)
- **Undo** — reverse the last run with `--undo`
- **Custom config** — define your own categories and extensions via a JSON file
- **Dry-run mode** — preview moves without touching anything
- **Duplicate handling** — renames collisions as `file_1.txt`, `file_2.txt`, etc.
- Installable as a CLI command (`organize`) via `pip install -e .`
- Full pytest test suite

---

## Installation

```bash
# Install as an editable package (adds the `organize` command)
pip install -e ".[dev]"
```

Or just run directly without installing:

```bash
python main.py --path /path/to/folder
```

---

## Usage

```bash
# Organize a folder
organize --path ~/Downloads

# Preview what would happen (no files moved)
organize --path ~/Downloads --dry-run

# Undo the last organize run
organize --path ~/Downloads --undo

# Use a custom config file
organize --path ~/Downloads --config my_config.json

# Generate a starter config in the current directory
organize --init-config
```

---

## Custom Config

Run `organize --init-config` to generate an `organizer_config.json` in your current directory, then edit it:

```json
{
  "Images":    [".jpg", ".jpeg", ".png", ".webp"],
  "Documents": [".pdf", ".docx", ".txt", ".md"],
  "MyCustom":  [".sketch", ".fig"]
}
```

The config is auto-discovered if it's named `organizer_config.json` and lives in the current working directory. Pass `--config path/to/file.json` to use one anywhere.

---

## Undo

Every real run writes a `.organizer_log.json` inside the organized folder. Running `--undo` reverses the most recent run and removes that log entry. Multiple undo levels are supported — each run appends to the log.

```bash
organize --path ~/Downloads          # run 1
organize --path ~/Downloads          # run 2
organize --path ~/Downloads --undo   # reverses run 2
organize --path ~/Downloads --undo   # reverses run 1
```

---

## Running Tests

```bash
pytest                        # run all tests
pytest -v                     # verbose output
pytest --cov=. --cov-report=term-missing   # with coverage
```

---

## Project Structure

```
file-organizer/
├── main.py                  # CLI entry point
├── organizer.py             # Core move logic, undo, log writing
├── config.py                # Config loading and validation
├── organizer_config.json    # Sample/default config (edit this)
├── pyproject.toml           # Packaging and dev dependencies
├── README.md
└── tests/
    ├── test_organizer.py    # Tests for move logic and undo
    └── test_config.py       # Tests for config loading
```

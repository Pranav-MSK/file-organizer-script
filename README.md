# File Organizer Script

A beginner-friendly Python CLI tool that organizes files inside a folder by file type. Files are moved into category folders such as Images, Documents, Videos, Audio, Archives, and Others.

## Features

- Organizes files by type in a specified folder
- Supports common file categories:
  - Images: `jpg`, `jpeg`, `png`, `gif`
  - Documents: `pdf`, `docx`, `txt`
  - Videos: `mp4`, `mkv`, `avi`
  - Audio: `mp3`, `wav`
  - Archives: `zip`, `rar`
  - Others: all other file types
- Automatically creates category folders if needed
- Renames duplicate files using `_1`, `_2`, etc.
- Prints a summary of files moved per category
- Supports a dry run mode to preview actions

## Installation

1. Clone or download this repository.
2. Make sure you have Python installed (Python 3.7+ recommended).
3. No extra packages are required; the project uses only Python standard libraries.

## Usage

Run the script from the repository folder:

```bash
python main.py --path /path/to/folder
```

To use interactive folder input:

```bash
python main.py
```

To preview changes without moving files:

```bash
python main.py --path /path/to/folder --dry-run
```

## Example output

```text
Organizing folder: C:\Users\user\Downloads\example
Moved: 'photo.jpg' -> 'Images/'
Moved: 'document.pdf' -> 'Documents/'
Moved: 'song.mp3' -> 'Audio/'

Summary:
  Images: 1
  Documents: 1
  Videos: 0
  Audio: 1
  Archives: 0
  Others: 0

Done.
```

## GitHub push commands

After creating a repository on GitHub, run:

```bash
git remote add origin https://github.com/<your-username>/file-organizer-script.git
git branch -M main
git push -u origin main
```

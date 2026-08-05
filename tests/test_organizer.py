"""Tests for organizer.py — core move logic, undo, and duplicate handling."""

import json
import shutil
import tempfile
from pathlib import Path

import pytest

from organizer import (
    UNDO_LOG_FILENAME,
    get_category,
    organize_folder,
    resolve_duplicate_name,
    undo_last_run,
    write_undo_log,
)

CATEGORY_EXTENSIONS = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt"],
    "Videos": [".mp4", ".mkv"],
    "Audio": [".mp3", ".wav"],
    "Archives": [".zip", ".rar"],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_files(folder: Path, names: list[str]) -> list[Path]:
    """Create empty files with the given names inside folder."""
    paths = []
    for name in names:
        p = folder / name
        p.touch()
        paths.append(p)
    return paths


# ---------------------------------------------------------------------------
# get_category
# ---------------------------------------------------------------------------

class TestGetCategory:
    def test_known_image_extension(self, tmp_path):
        f = tmp_path / "photo.jpg"
        assert get_category(f, CATEGORY_EXTENSIONS) == "Images"

    def test_uppercase_extension_normalised(self, tmp_path):
        f = tmp_path / "photo.JPG"
        # get_category lower-cases the suffix
        assert get_category(f, CATEGORY_EXTENSIONS) == "Images"

    def test_unknown_extension_returns_others(self, tmp_path):
        f = tmp_path / "weird.xyz"
        assert get_category(f, CATEGORY_EXTENSIONS) == "Others"

    def test_no_extension_returns_others(self, tmp_path):
        f = tmp_path / "Makefile"
        assert get_category(f, CATEGORY_EXTENSIONS) == "Others"

    def test_pdf_is_document(self, tmp_path):
        f = tmp_path / "report.pdf"
        assert get_category(f, CATEGORY_EXTENSIONS) == "Documents"


# ---------------------------------------------------------------------------
# resolve_duplicate_name
# ---------------------------------------------------------------------------

class TestResolveDuplicateName:
    def test_no_conflict_returns_original(self, tmp_path):
        dest = tmp_path / "file.txt"
        assert resolve_duplicate_name(dest) == dest

    def test_single_conflict_appends_1(self, tmp_path):
        dest = tmp_path / "file.txt"
        dest.touch()
        result = resolve_duplicate_name(dest)
        assert result == tmp_path / "file_1.txt"

    def test_multiple_conflicts_increments(self, tmp_path):
        for name in ("file.txt", "file_1.txt", "file_2.txt"):
            (tmp_path / name).touch()
        result = resolve_duplicate_name(tmp_path / "file.txt")
        assert result == tmp_path / "file_3.txt"


# ---------------------------------------------------------------------------
# organize_folder — dry run
# ---------------------------------------------------------------------------

class TestOrganizeFolderDryRun:
    def test_dry_run_moves_nothing(self, tmp_path):
        make_files(tmp_path, ["photo.jpg", "doc.pdf", "song.mp3"])
        organize_folder(tmp_path, dry_run=True)
        # All original files should still exist at the root.
        assert (tmp_path / "photo.jpg").exists()
        assert (tmp_path / "doc.pdf").exists()
        assert (tmp_path / "song.mp3").exists()

    def test_dry_run_creates_no_undo_log(self, tmp_path):
        make_files(tmp_path, ["photo.jpg"])
        organize_folder(tmp_path, dry_run=True)
        assert not (tmp_path / UNDO_LOG_FILENAME).exists()


# ---------------------------------------------------------------------------
# organize_folder — real run
# ---------------------------------------------------------------------------

class TestOrganizeFolder:
    def test_files_moved_to_correct_categories(self, tmp_path):
        make_files(tmp_path, ["photo.jpg", "report.pdf", "clip.mp4", "music.mp3", "data.zip"])
        organize_folder(tmp_path)
        assert (tmp_path / "Images" / "photo.jpg").exists()
        assert (tmp_path / "Documents" / "report.pdf").exists()
        assert (tmp_path / "Videos" / "clip.mp4").exists()
        assert (tmp_path / "Audio" / "music.mp3").exists()
        assert (tmp_path / "Archives" / "data.zip").exists()

    def test_unknown_extension_goes_to_others(self, tmp_path):
        make_files(tmp_path, ["mystery.xyz"])
        organize_folder(tmp_path)
        assert (tmp_path / "Others" / "mystery.xyz").exists()

    def test_summary_counts_are_correct(self, tmp_path):
        make_files(tmp_path, ["a.jpg", "b.jpg", "c.pdf"])
        summary = organize_folder(tmp_path)
        assert summary["Images"] == 2
        assert summary["Documents"] == 1

    def test_original_files_no_longer_at_root(self, tmp_path):
        make_files(tmp_path, ["photo.jpg"])
        organize_folder(tmp_path)
        assert not (tmp_path / "photo.jpg").exists()

    def test_undo_log_written_after_real_run(self, tmp_path):
        make_files(tmp_path, ["photo.jpg"])
        organize_folder(tmp_path)
        assert (tmp_path / UNDO_LOG_FILENAME).exists()

    def test_duplicate_files_renamed(self, tmp_path):
        make_files(tmp_path, ["photo.jpg"])
        organize_folder(tmp_path)
        # Add another photo.jpg to the root and organize again.
        (tmp_path / "photo.jpg").touch()
        organize_folder(tmp_path)
        assert (tmp_path / "Images" / "photo.jpg").exists()
        assert (tmp_path / "Images" / "photo_1.jpg").exists()

    def test_subdirectories_are_skipped(self, tmp_path):
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "nested.jpg").touch()
        organize_folder(tmp_path)
        # The nested file should not have been moved.
        assert (subdir / "nested.jpg").exists()


# ---------------------------------------------------------------------------
# write_undo_log
# ---------------------------------------------------------------------------

class TestWriteUndoLog:
    def test_log_file_created(self, tmp_path):
        write_undo_log(tmp_path, [{"src": "a", "dst": "b"}])
        assert (tmp_path / UNDO_LOG_FILENAME).exists()

    def test_log_contains_moves(self, tmp_path):
        moves = [{"src": "Images/photo.jpg", "dst": "photo.jpg"}]
        write_undo_log(tmp_path, moves)
        with open(tmp_path / UNDO_LOG_FILENAME) as f:
            data = json.load(f)
        assert data[0]["moves"] == moves

    def test_multiple_runs_appended(self, tmp_path):
        write_undo_log(tmp_path, [{"src": "a", "dst": "b"}])
        write_undo_log(tmp_path, [{"src": "c", "dst": "d"}])
        with open(tmp_path / UNDO_LOG_FILENAME) as f:
            data = json.load(f)
        assert len(data) == 2


# ---------------------------------------------------------------------------
# undo_last_run
# ---------------------------------------------------------------------------

class TestUndoLastRun:
    def test_undo_restores_files(self, tmp_path):
        make_files(tmp_path, ["photo.jpg", "report.pdf"])
        organize_folder(tmp_path)
        # Files are now in category folders; undo should bring them back.
        undo_last_run(tmp_path)
        assert (tmp_path / "photo.jpg").exists()
        assert (tmp_path / "report.pdf").exists()

    def test_undo_removes_empty_category_folders(self, tmp_path):
        make_files(tmp_path, ["photo.jpg"])
        organize_folder(tmp_path)
        undo_last_run(tmp_path)
        assert not (tmp_path / "Images").exists()

    def test_undo_removes_last_log_entry(self, tmp_path):
        make_files(tmp_path, ["photo.jpg"])
        organize_folder(tmp_path)
        undo_last_run(tmp_path)
        # Log file should be gone because there are no more entries.
        assert not (tmp_path / UNDO_LOG_FILENAME).exists()

    def test_undo_with_no_log_is_safe(self, tmp_path, capsys):
        undo_last_run(tmp_path)
        captured = capsys.readouterr()
        assert "No undo log" in captured.out

    def test_undo_preserves_earlier_runs_in_log(self, tmp_path):
        make_files(tmp_path, ["a.jpg"])
        organize_folder(tmp_path)
        # Move a.jpg back manually and do a second run.
        shutil.move(str(tmp_path / "Images" / "a.jpg"), str(tmp_path / "a.jpg"))
        (tmp_path / "Images").rmdir()
        make_files(tmp_path, ["b.pdf"])
        organize_folder(tmp_path)

        undo_last_run(tmp_path)

        # The log from the first run should still exist.
        log_path = tmp_path / UNDO_LOG_FILENAME
        assert log_path.exists()
        with open(log_path) as f:
            data = json.load(f)
        assert len(data) == 1

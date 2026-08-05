"""Tests for config.py — loading, validation, and defaults."""

import json
from pathlib import Path

import pytest

from config import (
    DEFAULT_CONFIG,
    create_default_config,
    load_config,
)


class TestLoadConfigDefaults:
    def test_returns_default_when_no_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        result = load_config(None)
        assert result == DEFAULT_CONFIG

    def test_default_config_has_expected_categories(self):
        for category in ("Images", "Documents", "Videos", "Audio", "Archives"):
            assert category in DEFAULT_CONFIG

    def test_default_extensions_are_lowercase_with_dot(self):
        for extensions in DEFAULT_CONFIG.values():
            for ext in extensions:
                assert ext.startswith("."), f"'{ext}' missing leading dot"
                assert ext == ext.lower(), f"'{ext}' is not lowercase"


class TestLoadConfigFromFile:
    def test_loads_custom_config(self, tmp_path):
        cfg = {"MyType": [".foo", ".bar"]}
        config_file = tmp_path / "custom.json"
        config_file.write_text(json.dumps(cfg))
        result = load_config(config_file)
        assert result == {"MyType": [".foo", ".bar"]}

    def test_normalises_extensions_without_dot(self, tmp_path):
        cfg = {"Images": ["jpg", "png"]}
        config_file = tmp_path / "cfg.json"
        config_file.write_text(json.dumps(cfg))
        result = load_config(config_file)
        assert ".jpg" in result["Images"]
        assert ".png" in result["Images"]

    def test_normalises_uppercase_extensions(self, tmp_path):
        cfg = {"Images": [".JPG", ".PNG"]}
        config_file = tmp_path / "cfg.json"
        config_file.write_text(json.dumps(cfg))
        result = load_config(config_file)
        assert ".jpg" in result["Images"]
        assert ".png" in result["Images"]

    def test_raises_on_missing_config_file(self, tmp_path):
        missing = tmp_path / "nope.json"
        with pytest.raises(FileNotFoundError):
            load_config(missing)

    def test_raises_on_invalid_json(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text("not json {{{")
        with pytest.raises(ValueError, match="Invalid JSON"):
            load_config(bad)

    def test_raises_when_root_is_not_dict(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text(json.dumps([1, 2, 3]))
        with pytest.raises(ValueError, match="must be a JSON object"):
            load_config(bad)

    def test_raises_when_extensions_not_list(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text(json.dumps({"Images": ".jpg"}))
        with pytest.raises(ValueError, match="list of strings"):
            load_config(bad)

    def test_auto_discovers_config_in_cwd(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        cfg = {"Stuff": [".stuff"]}
        (tmp_path / "organizer_config.json").write_text(json.dumps(cfg))
        result = load_config(None)
        assert result == {"Stuff": [".stuff"]}


class TestCreateDefaultConfig:
    def test_creates_file(self, tmp_path):
        out = tmp_path / "organizer_config.json"
        create_default_config(out)
        assert out.exists()

    def test_created_file_is_valid_json(self, tmp_path):
        out = tmp_path / "organizer_config.json"
        create_default_config(out)
        data = json.loads(out.read_text())
        assert isinstance(data, dict)

    def test_created_file_matches_defaults(self, tmp_path):
        out = tmp_path / "organizer_config.json"
        create_default_config(out)
        data = json.loads(out.read_text())
        assert data == DEFAULT_CONFIG

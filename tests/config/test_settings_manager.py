import json

import pytest

from studytracker.config.settings import Settings, StorageType
from studytracker.config.settings_manager import SettingsManager


def test_load_creates_default_settings_when_file_does_not_exist(tmp_path):
    settings_file = tmp_path / "config" / "settings.json"
    manager = SettingsManager(settings_file)

    settings = manager.load()

    assert settings == Settings()
    assert settings_file.exists()


def test_load_creates_parent_directory(tmp_path):
    settings_file = tmp_path / "nested" / "config" / "settings.json"
    manager = SettingsManager(settings_file)

    manager.load()

    assert settings_file.parent.is_dir()


def test_save_persists_settings(tmp_path):
    settings_file = tmp_path / "settings.json"
    manager = SettingsManager(settings_file)

    settings = Settings(
        study_duration=50,
        short_break_duration=10,
        long_break_duration=20,
        pomodoros_before_long_break=3,
    )

    manager.save(settings)

    with settings_file.open(encoding="utf-8") as file:
        data = json.load(file)

    assert data["study_duration"] == 50
    assert data["short_break_duration"] == 10
    assert data["long_break_duration"] == 20
    assert data["pomodoros_before_long_break"] == 3


def test_load_restores_saved_settings(tmp_path):
    settings_file = tmp_path / "settings.json"
    manager = SettingsManager(settings_file)

    expected = Settings(
        study_duration=50,
        short_break_duration=10,
        long_break_duration=20,
        pomodoros_before_long_break=3,
    )

    manager.save(expected)
    actual = manager.load()

    assert actual == expected


@pytest.mark.parametrize(
    "storage_type",
    [StorageType.LOCAL, StorageType.GOOGLE_SHEETS],
)
def test_save_and_load_preserves_storage_type(tmp_path, storage_type):
    settings_file = tmp_path / "settings.json"
    manager = SettingsManager(settings_file)

    settings = Settings(storage_type=storage_type)

    manager.save(settings)
    loaded_settings = manager.load()

    assert loaded_settings.storage_type == storage_type


def test_load_raises_error_for_invalid_json(tmp_path):
    settings_file = tmp_path / "settings.json"
    settings_file.write_text("{ invalid json", encoding="utf-8")

    manager = SettingsManager(settings_file)

    with pytest.raises(json.JSONDecodeError):
        manager.load()


def test_load_raises_error_for_non_object_json(tmp_path):
    settings_file = tmp_path / "settings.json"
    settings_file.write_text("[]", encoding="utf-8")

    manager = SettingsManager(settings_file)

    with pytest.raises(ValueError):
        manager.load()


def test_save_rejects_invalid_settings_object(tmp_path):
    manager = SettingsManager(tmp_path / "settings.json")

    with pytest.raises(TypeError):
        manager.save({"study_duration": 50})

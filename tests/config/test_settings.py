import pytest

from studytracker.config.settings import Settings, StorageType


def test_settings_default_values():
    settings = Settings()

    assert settings.study_duration == 25
    assert settings.short_break_duration == 5
    assert settings.long_break_duration == 15
    assert settings.pomodoros_before_long_break == 4
    assert settings.storage_type == StorageType.LOCAL


def test_settings_accepts_custom_values():
    settings = Settings(
        study_duration=50,
        short_break_duration=10,
        long_break_duration=20,
        pomodoros_before_long_break=3,
        storage_type=StorageType.GOOGLE_SHEETS,
    )

    assert settings.study_duration == 50
    assert settings.short_break_duration == 10
    assert settings.long_break_duration == 20
    assert settings.pomodoros_before_long_break == 3
    assert settings.storage_type == StorageType.GOOGLE_SHEETS


@pytest.mark.parametrize(
    "field",
    [
        "study_duration",
        "short_break_duration",
        "long_break_duration",
    ],
)
@pytest.mark.parametrize("value", [0, -1])
def test_settings_rejects_non_positive_durations(field, value):
    with pytest.raises(ValueError):
        Settings(**{field: value})


@pytest.mark.parametrize(
    "field",
    [
        "study_duration",
        "short_break_duration",
        "long_break_duration",
    ],
)
@pytest.mark.parametrize("value", [True, 1.5, "25"])
def test_settings_rejects_non_integer_durations(field, value):
    with pytest.raises(TypeError):
        Settings(**{field: value})


@pytest.mark.parametrize("value", [0, -1])
def test_settings_rejects_non_positive_pomodoros_count(value):
    with pytest.raises(ValueError):
        Settings(pomodoros_before_long_break=value)


@pytest.mark.parametrize("value", [True, 1.5, "4"])
def test_settings_rejects_non_integer_pomodoros_count(value):
    with pytest.raises(TypeError):
        Settings(pomodoros_before_long_break=value)


@pytest.mark.parametrize("value", ["local", "google_sheets", None])
def test_settings_rejects_invalid_storage_type(value):
    with pytest.raises(TypeError):
        Settings(storage_type=value)

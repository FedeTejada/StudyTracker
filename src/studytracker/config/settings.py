from dataclasses import dataclass
from enum import Enum


class StorageType(Enum):
    LOCAL = "local"
    GOOGLE_SHEETS = "google_sheets"


@dataclass
class Settings:
    study_duration: int = 25
    short_break_duration: int = 5
    long_break_duration: int = 15
    pomodoros_before_long_break: int = 4

    storage_type: StorageType = StorageType.LOCAL
    local_file_path: str | None = None
    google_spreadsheet_id: str | None = None

    display_mode: str = "tray"

    def __post_init__(self) -> None:
        durations = {
            "study_duration": self.study_duration,
            "short_break_duration": self.short_break_duration,
            "long_break_duration": self.long_break_duration,
        }

        for name, value in durations.items():
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be a bool or integer")

            if value <= 0:
                raise ValueError(f"{name} must be a positive integer")

        if isinstance(self.pomodoros_before_long_break, bool) or not isinstance(
            self.pomodoros_before_long_break, int
        ):
            raise TypeError("pomodoros_before_long_break must be an integer")

        if self.pomodoros_before_long_break <= 0:
            raise ValueError("pomodoros_before_long_break must be greater than zero")

        if not isinstance(self.storage_type, StorageType):
            raise TypeError("storage_type must be a StorageType")

import json
from dataclasses import asdict
from pathlib import Path

from platformdirs import user_config_path

from studytracker.config.settings import Settings, StorageType


class SettingsManager:
    def __init__(self, settings_file: Path | str | None = None) -> None:
        if settings_file is None:
            config_dir = user_config_path(
                "StudyTracker",
                appauthor=False,
            )
            settings_file = config_dir / "settings.json"

        self._settings_file = Path(settings_file)

    def load(self) -> Settings:
        if not self._settings_file.exists():
            settings = Settings()
            self.save(settings)
            return settings

        with self._settings_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Settings file must contain a JSON object")

        if "storage_type" in data:
            data["storage_type"] = StorageType(data["storage_type"])

        return Settings(**data)

    def save(self, settings: Settings) -> None:
        if not isinstance(settings, Settings):
            raise TypeError("settings must be a Settings instance")

        self._settings_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        data = asdict(settings)
        data["storage_type"] = settings.storage_type.value

        with self._settings_file.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

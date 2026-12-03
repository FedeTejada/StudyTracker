from dataclasses import dataclass
from datetime import datetime


@dataclass
class Session:
    started_at: datetime
    finished_at: datetime
    duration_seconds: int

    subject: str | None = None
    evaluation: str | None = None
    topic: str | None = None
    observation: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.started_at, datetime):
            raise TypeError("started_at must be a datetime")

        if not isinstance(self.finished_at, datetime):
            raise TypeError("finished_at must be a datetime")

        if self.finished_at < self.started_at:
            raise ValueError("finished_at cannot be earlier than started_at")

        if (
                isinstance(self.duration_seconds, bool)
                or not isinstance(self.duration_seconds, int)
        ):
            raise TypeError("duration_seconds must be an integer")

        if self.duration_seconds <= 0:
            raise ValueError("duration_seconds must be positive")
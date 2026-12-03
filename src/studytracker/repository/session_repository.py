from typing import Protocol

from studytracker.core.session import Session


class SessionRepository(Protocol):
    def save(self,session : Session) -> None:
        ...

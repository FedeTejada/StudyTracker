from collections.abc import Callable
from datetime import datetime

from studytracker.core.session import Session
from studytracker.core.timer import Timer
from studytracker.core.timer_state import TimerState
from studytracker.repository.session_repository import SessionRepository


class StudyController:
    def __init__(
        self,
        timer: Timer,
        session_repository: SessionRepository,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        self.timer = timer
        self.session_repository = session_repository
        self._clock = clock

        self._started_at: datetime | None = None
        self._subject: str | None = None
        self._evaluation: str | None = None
        self._topic: str | None = None
        self._observation: str | None = None
        self._pending_session: Session | None = None

    def start(
        self,
        subject: str | None = None,
        evaluation: str | None = None,
        topic: str | None = None,
        observation: str | None = None,
    ) -> None:
        if self._pending_session is not None:
            raise RuntimeError("Cannot start a new study while a session is pending")
        self.timer.start()

        self._started_at = self._clock()
        self._subject = subject
        self._evaluation = evaluation
        self._topic = topic
        self._observation = observation

    def pause(self) -> None:
        previous_state = self.timer.state

        self.timer.pause()

        if (
            previous_state == TimerState.RUNNING
            and self.timer.state == TimerState.FINISHED
        ):
            self._complete_session()

    def resume(self) -> None:
        self.timer.resume()

    def reset(self) -> None:
        self.timer.reset()
        self._clear_context()

    def tick(self) -> None:
        previous_state = self.timer.state

        self.timer.tick()

        if (
            previous_state == TimerState.RUNNING
            and self.timer.state == TimerState.FINISHED
        ):
            self._complete_session()

    def _complete_session(self) -> None:
        if self._started_at is None:
            raise RuntimeError("Study session has no start time")

        finished_at = self._clock()

        self._pending_session = Session(
            started_at=self._started_at,
            finished_at=finished_at,
            duration_seconds=round(self.timer.duration - self.timer.remaining),
            subject=self._subject,
            evaluation=self._evaluation,
            topic=self._topic,
            observation=self._observation,
        )

        self.retry_save()

    def _clear_context(self) -> None:
        self._started_at = None
        self._subject = None
        self._evaluation = None
        self._topic = None
        self._observation = None

    def retry_save(self) -> None:
        if self._pending_session is None:
            return

        self.session_repository.save(self._pending_session)

        self._pending_session = None
        self._clear_context()

    @property
    def remaining(self) -> float:
        return self.timer.remaining

    @property
    def state(self) -> TimerState:
        return self.timer.state

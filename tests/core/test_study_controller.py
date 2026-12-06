from datetime import datetime, timedelta

import pytest

from studytracker.core.session import Session
from studytracker.core.study_controller import StudyController
from studytracker.core.timer import Timer
from studytracker.core.timer_state import TimerState


class FakeSessionRepository:
    def __init__(self) -> None:
        self.sessions: list[Session] = []

    def save(self, session: Session) -> None:
        self.sessions.append(session)


class FakeClock:
    def __init__(self) -> None:
        self.current_time = 0.0

    def __call__(self) -> float:
        return self.current_time

    def advance(self, seconds: float) -> None:
        self.current_time += seconds


class FakeDateTimeClock:
    def __init__(self) -> None:
        self.current_time = datetime(2026, 11, 30, 10, 0, 0)

    def __call__(self) -> datetime:
        return self.current_time

    def advance(self, seconds: int) -> None:
        self.current_time += timedelta(seconds=seconds)


class FailingOnceSessionRepository(FakeSessionRepository):
    def __init__(self) -> None:
        super().__init__()
        self.should_fail = True

    def save(self, session: Session) -> None:
        if self.should_fail:
            self.should_fail = False
            raise OSError("Storage unavailable")

        super().save(session)


def test_failed_save_preserves_pending_session(
    controller: StudyController,
    fake_clock: FakeClock,
) -> None:
    repository = FailingOnceSessionRepository()
    controller.session_repository = repository

    controller.start(subject="Ingeniería de Software")
    fake_clock.advance(1500)

    with pytest.raises(OSError):
        controller.tick()

    assert controller._pending_session is not None
    assert repository.sessions == []


def test_cannot_start_while_session_is_pending(
    controller: StudyController,
    fake_clock: FakeClock,
) -> None:
    repository = FailingOnceSessionRepository()
    controller.session_repository = repository

    controller.start()
    fake_clock.advance(1500)

    with pytest.raises(OSError):
        controller.tick()

    with pytest.raises(RuntimeError):
        controller.start()


@pytest.fixture
def fake_clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def fake_datetime_clock() -> FakeDateTimeClock:
    return FakeDateTimeClock()


@pytest.fixture
def repository() -> FakeSessionRepository:
    return FakeSessionRepository()


@pytest.fixture
def controller(
    fake_clock: FakeClock,
    fake_datetime_clock: FakeDateTimeClock,
    repository: FakeSessionRepository,
) -> StudyController:
    timer = Timer(duration=1500, clock=fake_clock)

    return StudyController(
        timer=timer,
        session_repository=repository,
        clock=fake_datetime_clock,
    )


def test_start_study(controller: StudyController) -> None:
    controller.start(
        subject="Ingeniería de Software",
        evaluation="Tercer parcial",
        topic="Patrones de diseño",
        observation="Repasar Strategy",
    )

    assert controller.timer.state == TimerState.RUNNING
    assert controller._started_at == datetime(2026, 11, 30, 10, 0, 0)
    assert controller._subject == "Ingeniería de Software"
    assert controller._evaluation == "Tercer parcial"
    assert controller._topic == "Patrones de diseño"
    assert controller._observation == "Repasar Strategy"


def test_pause_study(controller: StudyController) -> None:
    controller.start()
    controller.pause()

    assert controller.timer.state == TimerState.PAUSED


def test_resume_study(controller: StudyController) -> None:
    controller.start()
    controller.pause()
    controller.resume()

    assert controller.timer.state == TimerState.RUNNING


def test_reset_study(
    controller: StudyController,
    repository: FakeSessionRepository,
) -> None:
    controller.start(subject="Ingeniería de Software")
    controller.reset()

    assert controller.timer.state == TimerState.IDLE
    assert controller._started_at is None
    assert controller._subject is None
    assert repository.sessions == []


def test_completed_study_saves_session(
    controller: StudyController,
    fake_clock: FakeClock,
    fake_datetime_clock: FakeDateTimeClock,
    repository: FakeSessionRepository,
) -> None:
    controller.start(
        subject="Ingeniería de Software",
        evaluation="Tercer parcial",
        topic="Patrones de diseño",
        observation="Repasar Strategy",
    )

    fake_clock.advance(1500)
    fake_datetime_clock.advance(1500)

    controller.tick()

    assert len(repository.sessions) == 1

    session = repository.sessions[0]

    assert session.started_at == datetime(2026, 11, 30, 10, 0, 0)
    assert session.finished_at == datetime(2026, 11, 30, 10, 25, 0)
    assert session.duration_seconds == 1500
    assert session.subject == "Ingeniería de Software"
    assert session.evaluation == "Tercer parcial"
    assert session.topic == "Patrones de diseño"
    assert session.observation == "Repasar Strategy"


def test_completed_study_is_saved_only_once(
    controller: StudyController,
    fake_clock: FakeClock,
    repository: FakeSessionRepository,
) -> None:
    controller.start()

    fake_clock.advance(1500)
    controller.tick()

    controller.tick()
    controller.tick()

    assert len(repository.sessions) == 1


def test_interrupted_study_is_not_saved(
    controller: StudyController,
    fake_clock: FakeClock,
    repository: FakeSessionRepository,
) -> None:
    controller.start(subject="Ingeniería de Software")

    fake_clock.advance(600)
    controller.reset()

    assert repository.sessions == []


def test_pause_completes_session_when_timer_has_expired(
    controller,
    fake_clock,
    fake_datetime_clock,
    repository,
):
    controller.start(subject="Matemática Discreta")

    fake_clock.advance(controller.timer.duration)
    fake_datetime_clock.advance(controller.timer.duration)

    controller.pause()

    assert controller.state == TimerState.FINISHED
    assert len(repository.sessions) == 1

    session = repository.sessions[0]

    assert session.subject == "Matemática Discreta"
    assert session.duration_seconds == controller.timer.duration

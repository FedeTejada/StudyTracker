
from datetime import datetime, timedelta

import pytest

from studytracker.core.session import Session


@pytest.fixture
def valid_session_data() -> dict:
    started_at = datetime(2026, 11, 29, 10, 0, 0)

    return {
        "started_at": started_at,
        "finished_at": started_at + timedelta(minutes=25),
        "duration_seconds": 1500,
    }


def test_create_session_with_valid_data(valid_session_data: dict) -> None:
    session = Session(**valid_session_data)

    assert session.started_at == valid_session_data["started_at"]
    assert session.finished_at == valid_session_data["finished_at"]
    assert session.duration_seconds == 1500


def test_create_session_with_optional_attributes(
    valid_session_data: dict,
) -> None:
    valid_session_data.update(
        {
            "subject": "Ingeniería de Software",
            "evaluation": "Tercer parcial",
            "topic": "Patrones de diseño",
            "observation": "Repasar Strategy",
        }
    )

    session = Session(**valid_session_data)

    assert session.subject == "Ingeniería de Software"
    assert session.evaluation == "Tercer parcial"
    assert session.topic == "Patrones de diseño"
    assert session.observation == "Repasar Strategy"


def test_optional_attributes_default_to_none(
    valid_session_data: dict,
) -> None:
    session = Session(**valid_session_data)

    assert session.subject is None
    assert session.evaluation is None
    assert session.topic is None
    assert session.observation is None


@pytest.mark.parametrize("duration", [0, -1, -1500])
def test_duration_must_be_positive(
    valid_session_data: dict,
    duration: int,
) -> None:
    valid_session_data["duration_seconds"] = duration

    with pytest.raises(ValueError):
        Session(**valid_session_data)


@pytest.mark.parametrize("duration", [1500.5, "1500", True, False])
def test_duration_must_be_integer(
    valid_session_data: dict,
    duration: object,
) -> None:
    valid_session_data["duration_seconds"] = duration

    with pytest.raises(TypeError):
        Session(**valid_session_data)


@pytest.mark.parametrize("field", ["started_at", "finished_at"])
def test_dates_must_be_datetime(
    valid_session_data: dict,
    field: str,
) -> None:
    valid_session_data[field] = "2026-11-29"

    with pytest.raises(TypeError):
        Session(**valid_session_data)


def test_finished_at_cannot_be_before_started_at(
    valid_session_data: dict,
) -> None:
    valid_session_data["finished_at"] = (
        valid_session_data["started_at"] - timedelta(minutes=1)
    )

    with pytest.raises(ValueError):
        Session(**valid_session_data)

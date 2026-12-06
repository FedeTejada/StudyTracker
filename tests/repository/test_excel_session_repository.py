from datetime import date, datetime
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table

from studytracker.core.session import Session
from studytracker.repository.excel_session_repository import (
    ExcelSessionRepository,
)

SHEET_NAME = "Registro Pomodoro"
HEADERS = [
    "Fecha ",
    "Pomodoro",
    "Materia",
    "Evaluacion",
    "Tema",
    "Observacion",
]


def build_workbook(
    path: Path,
    existing_rows: int = 2,
    headers: list[str] | None = None,
    sheet_name: str = SHEET_NAME,
) -> None:
    """Create a workbook that mimics the real tracking spreadsheet."""
    workbook = Workbook()

    dashboard = workbook.active
    dashboard.title = "Dashboard"
    dashboard["A1"] = "dashboard intacto"

    sheet = workbook.create_sheet(sheet_name)
    header_row = HEADERS if headers is None else headers
    sheet.append(header_row)

    for index in range(existing_rows):
        sheet.append(
            [
                datetime(2026, 12, 1 + index),
                "25min",
                "Ing de software 1",
                "Parcial 3",
                "Testing",
                None,
            ]
        )

    # The real sheet is pre-formatted up to row 1000, so max_row is 1000.
    sheet["A1000"].number_format = "d/M/yyyy"

    # The table range is deliberately stale, as in the real file.
    last_column = get_column_letter(len(header_row))
    sheet.add_table(Table(displayName="Table_1", ref=f"A1:{last_column}2"))

    workbook.save(path)


def make_session(**overrides: object) -> Session:
    data = {
        "started_at": datetime(2026, 12, 6, 10, 0, 0),
        "finished_at": datetime(2026, 12, 6, 10, 25, 0),
        "duration_seconds": 1500,
        "subject": "Ing de software 1",
        "evaluation": "Final",
        "topic": "Patrones de diseño",
        "observation": "Repasar Strategy",
    }
    data.update(overrides)

    return Session(**data)


def read_row(path: Path, row: int) -> list[object]:
    workbook = load_workbook(path)

    try:
        return [cell.value for cell in workbook[SHEET_NAME][row]][:6]
    finally:
        workbook.close()


@pytest.fixture
def excel_file(tmp_path: Path) -> Path:
    path = tmp_path / "Seguimiento_Universidad.xlsx"
    build_workbook(path)

    return path


@pytest.fixture
def repository(excel_file: Path) -> ExcelSessionRepository:
    return ExcelSessionRepository(excel_file)


def test_save_writes_session_in_first_empty_row(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(make_session())

    assert read_row(excel_file, 4) == [
        datetime(2026, 12, 6),
        "25min",
        "Ing de software 1",
        "Final",
        "Patrones de diseño",
        "Repasar Strategy",
    ]


def test_save_appends_consecutive_sessions(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(make_session(topic="Primero"))
    repository.save(make_session(topic="Segundo"))

    assert read_row(excel_file, 4)[4] == "Primero"
    assert read_row(excel_file, 5)[4] == "Segundo"


def test_save_into_sheet_without_data_writes_in_row_two(
    tmp_path: Path,
) -> None:
    path = tmp_path / "empty.xlsx"
    build_workbook(path, existing_rows=0)

    ExcelSessionRepository(path).save(make_session())

    assert read_row(path, 2)[2] == "Ing de software 1"


def test_save_writes_date_as_real_date(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(make_session())

    cell = load_workbook(excel_file)[SHEET_NAME]["A4"]

    assert cell.value.date() == date(2026, 12, 6)
    assert cell.number_format == "d/M/yyyy"


@pytest.mark.parametrize(
    ("duration_seconds", "expected"),
    [(1500, "25min"), (1800, "30min"), (1499, "25min")],
)
def test_save_writes_pomodoro_as_minutes_text(
    repository: ExcelSessionRepository,
    excel_file: Path,
    duration_seconds: int,
    expected: str,
) -> None:
    repository.save(make_session(duration_seconds=duration_seconds))

    assert read_row(excel_file, 4)[1] == expected


def test_save_leaves_empty_cells_for_missing_optional_fields(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(
        make_session(
            subject=None,
            evaluation=None,
            topic=None,
            observation=None,
        )
    )

    assert read_row(excel_file, 4)[2:] == [None, None, None, None]


def test_save_preserves_existing_rows_and_other_sheets(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(make_session())

    workbook = load_workbook(excel_file)

    assert workbook.sheetnames == ["Dashboard", SHEET_NAME]
    assert workbook["Dashboard"]["A1"].value == "dashboard intacto"
    assert read_row(excel_file, 2)[4] == "Testing"
    assert read_row(excel_file, 3)[4] == "Testing"


def test_save_extends_table_range(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(make_session())
    repository.save(make_session())

    sheet = load_workbook(excel_file)[SHEET_NAME]

    assert sheet.tables["Table_1"].ref == "A1:F5"


def test_save_finds_columns_by_header_name(tmp_path: Path) -> None:
    path = tmp_path / "reordered.xlsx"
    build_workbook(
        path,
        existing_rows=0,
        headers=[
            "Materia",
            "Observacion",
            "Fecha",
            "Tema",
            "Evaluacion",
            "Pomodoro",
        ],
    )

    ExcelSessionRepository(path).save(make_session())

    assert read_row(path, 2) == [
        "Ing de software 1",
        "Repasar Strategy",
        datetime(2026, 12, 6),
        "Patrones de diseño",
        "Final",
        "25min",
    ]


def test_save_raises_when_file_does_not_exist(tmp_path: Path) -> None:
    path = tmp_path / "missing.xlsx"
    repository = ExcelSessionRepository(path)

    with pytest.raises(FileNotFoundError):
        repository.save(make_session())

    assert not path.exists()


def test_save_raises_when_sheet_does_not_exist(tmp_path: Path) -> None:
    path = tmp_path / "other_sheet.xlsx"
    build_workbook(path, sheet_name="Otra hoja")

    with pytest.raises(ValueError, match="Registro Pomodoro"):
        ExcelSessionRepository(path).save(make_session())


def test_save_raises_when_a_column_is_missing(tmp_path: Path) -> None:
    path = tmp_path / "missing_column.xlsx"
    build_workbook(
        path,
        headers=["Fecha", "Pomodoro", "Materia", "Evaluacion", "Tema"],
    )

    with pytest.raises(ValueError, match="observacion"):
        ExcelSessionRepository(path).save(make_session())


def test_save_does_not_leave_temporary_files(
    repository: ExcelSessionRepository,
    excel_file: Path,
) -> None:
    repository.save(make_session())

    assert [path.name for path in excel_file.parent.iterdir()] == [excel_file.name]


def test_failed_save_does_not_modify_file(
    repository: ExcelSessionRepository,
    excel_file: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = excel_file.read_bytes()

    def fail(*args: object, **kwargs: object) -> None:
        raise PermissionError("File is open in Excel")

    monkeypatch.setattr("os.replace", fail)

    with pytest.raises(PermissionError):
        repository.save(make_session())

    assert excel_file.read_bytes() == original
    assert [path.name for path in excel_file.parent.iterdir()] == [excel_file.name]

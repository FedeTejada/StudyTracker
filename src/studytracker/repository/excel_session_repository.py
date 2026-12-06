import os
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter, range_boundaries
from openpyxl.worksheet.worksheet import Worksheet

from studytracker.core.session import Session

DEFAULT_SHEET_NAME = "Registro Pomodoro"
DATE_FORMAT = "d/M/yyyy"

# Header text in the sheet (normalized) -> Session attribute.
# "fecha" and "pomodoro" are derived values, so they are handled separately.
_OPTIONAL_COLUMNS = {
    "materia": "subject",
    "evaluacion": "evaluation",
    "tema": "topic",
    "observacion": "observation",
}
_REQUIRED_HEADERS = ("fecha", "pomodoro", *_OPTIONAL_COLUMNS)


def _normalize(header: object) -> str:
    return str(header).strip().casefold()


class ExcelSessionRepository:
    """Appends study sessions to the 'Registro Pomodoro' sheet of an .xlsx file.

    Columns are located by header name, so the sheet may reorder them or
    include trailing spaces in the headers (e.g. "Fecha ").
    """

    def __init__(
        self,
        file_path: Path | str,
        sheet_name: str = DEFAULT_SHEET_NAME,
    ) -> None:
        self._file_path = Path(file_path)
        self._sheet_name = sheet_name

    def save(self, session: Session) -> None:
        if not self._file_path.exists():
            raise FileNotFoundError(f"Excel file not found: {self._file_path}")

        workbook = load_workbook(self._file_path)

        try:
            if self._sheet_name not in workbook.sheetnames:
                raise ValueError(
                    f"Sheet '{self._sheet_name}' not found in {self._file_path.name}"
                )

            sheet = workbook[self._sheet_name]
            columns = self._find_columns(sheet)
            row = self._next_empty_row(sheet, columns)

            self._write_row(sheet, row, columns, session)
            self._extend_tables(sheet, row)
            self._write_atomically(workbook)
        finally:
            workbook.close()

    def _find_columns(self, sheet: Worksheet) -> dict[str, int]:
        columns: dict[str, int] = {}

        for cell in sheet[1]:
            if cell.value is not None:
                columns.setdefault(_normalize(cell.value), cell.column)

        missing = [name for name in _REQUIRED_HEADERS if name not in columns]

        if missing:
            raise ValueError(
                f"Sheet '{self._sheet_name}' is missing columns: {', '.join(missing)}"
            )

        return {name: columns[name] for name in _REQUIRED_HEADERS}

    @staticmethod
    def _next_empty_row(sheet: Worksheet, columns: dict[str, int]) -> int:
        # The sheet is pre-formatted up to row ~1000, so max_row cannot be
        # trusted: look for the last row that actually holds data.
        for row in range(sheet.max_row, 1, -1):
            if any(
                sheet.cell(row=row, column=column).value is not None
                for column in columns.values()
            ):
                return row + 1

        return 2

    @staticmethod
    def _write_row(
        sheet: Worksheet,
        row: int,
        columns: dict[str, int],
        session: Session,
    ) -> None:
        date_cell = sheet.cell(row=row, column=columns["fecha"])
        date_cell.value = session.started_at.date()
        date_cell.number_format = DATE_FORMAT

        minutes = round(session.duration_seconds / 60)
        sheet.cell(row=row, column=columns["pomodoro"]).value = f"{minutes}min"

        for header, attribute in _OPTIONAL_COLUMNS.items():
            sheet.cell(row=row, column=columns[header]).value = getattr(
                session, attribute
            )

    @staticmethod
    def _extend_tables(sheet: Worksheet, row: int) -> None:
        # Excel tables do not grow when a row is written from code.
        for table in sheet.tables.values():
            min_col, min_row, max_col, max_row = range_boundaries(table.ref)

            if min_row != 1 or row <= max_row:
                continue

            new_ref = (
                f"{get_column_letter(min_col)}{min_row}:"
                f"{get_column_letter(max_col)}{row}"
            )
            table.ref = new_ref

            if table.autoFilter is not None:
                table.autoFilter.ref = new_ref

    def _write_atomically(self, workbook: Workbook) -> None:
        # Save to a temporary file first so a failed write cannot corrupt
        # the existing records.
        temp_path = self._file_path.with_name(self._file_path.name + ".tmp")

        try:
            workbook.save(temp_path)
            os.replace(temp_path, self._file_path)
        finally:
            temp_path.unlink(missing_ok=True)

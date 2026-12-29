import logging
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any
from datetime import date

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

log = logging.getLogger(__name__)
class FileLockedError(RuntimeError):
    """The Excel file is open in another program."""

NOT_MENTIONED = "Not mentioned"
COLUMNS = [
    ("Title", "title"),
    ("Company", "company"),
    ("Location", "location"),
    ("Work Mode", "work_mode"),
    ("Paid", "is_paid"),
    ("Stipend", "stipend"),
    ("Last Date to Apply", "last_date"),
    ("Posted Date", "posted_date"),
    ("Source", "source"),
    ("Link", "url"),
    ("First Seen", "first_seen"),
    ("Stipend / Salary", "stipend"),
    ("Searched Role", "designation"),
    ("Type", "job_type"),
]

KEYS = [key for _, key in COLUMNS]
URL_INDEX = KEYS.index("url")
FIRST_SEEN_INDEX = KEYS.index("first_seen")
POSTED_INDEX = KEYS.index("posted_date")
TYPE_INDEX = KEYS.index("job_type")
WIDTHS = {"Title": 45, "Company": 30, "Location": 28, "Stipend": 22, "Last Date to Apply": 20, "Link": 40}


def _cell(key: str, value: Any) -> Any:
    if key == "is_paid":
        return {True: "Paid", False: "Unpaid"}.get(value, NOT_MENTIONED)
    if value is None or value == "":
        return NOT_MENTIONED
    if key == "work_mode":
        return str(value).capitalize()
    return value


def _to_cells(row: dict[str, Any], first_seen: str) -> list[Any]:
    data = {**row, "first_seen": first_seen}
    return [_cell(key, data.get(key)) for key in KEYS]


def _load(path: Path) -> dict[str, list[Any]]:
    if not path.exists():
        return {}
    worksheet = load_workbook(path).active
    existing: dict[str, list[Any]] = {}
    for values in worksheet.iter_rows(min_row=2, values_only=True):
        cells = (list(values) + [None] * len(COLUMNS))[: len(COLUMNS)]
        if cells[TYPE_INDEX] is None:
            cells[TYPE_INDEX] = "Internship"
        if cells[URL_INDEX]:
            existing[str(cells[URL_INDEX])] = cells
    return existing


def _sort_key(cells: list[Any]) -> str:
    posted = cells[POSTED_INDEX]
    return "" if posted in (None, NOT_MENTIONED) else str(posted)


def _write(path: Path, rows: list[list[Any]]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Internships"
    sheet.append([name for name, _ in COLUMNS])
    for cells in rows:
        sheet.append(cells)
        link = sheet.cell(row=sheet.max_row, column=URL_INDEX + 1)
        link.hyperlink = str(link.value)
        link.style = "Hyperlink"
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for index, (name, _) in enumerate(COLUMNS, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = WIDTHS.get(name, 16)
    workbook.save(path)


# 3. replace the whole _save_safely function with this
def _save_safely(path: Path, rows: list[list[Any]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.stem + ".tmp.xlsx")
    _write(temp, rows)  # 1. write a temp file first
    try:
        os.replace(temp, path)  # 2. then swap it in, in one step
    except PermissionError as exc:  # Windows: the file is open in Excel
        temp.unlink(missing_ok=True)
        raise FileLockedError(
            f"{path} is open in another program (Excel?). Close it and run again."
        ) from exc
    return path


def upsert(path: Path, rows: list[dict[str, Any]], today: date) -> tuple[dict[str, int], Path]:
    existing = _load(path)
    added = updated = 0
    for row in rows:
        url = row["url"]
        if url in existing:
            first_seen = existing[url][FIRST_SEEN_INDEX] or today.isoformat()
            updated += 1
        else:
            first_seen = today.isoformat()
            added += 1
        existing[url] = _to_cells(row, first_seen)
    ordered = sorted(existing.values(), key=_sort_key, reverse=True)
    saved_to = _save_safely(path, ordered)
    return {"added": added, "updated": updated, "total": len(ordered)}, saved_to
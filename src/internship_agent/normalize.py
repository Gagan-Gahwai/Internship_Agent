import re
import logging
from datetime import date, datetime
from typing import Any

from pydantic import ValidationError

from internship_agent.schemas import Internship, WorkMode

JOB_TYPES = {
    "INTERN": "Internship",
    "FULLTIME": "Full-time",
    "PARTTIME": "Part-time",
    "CONTRACTOR": "Contract",
}
INTERN_WORD = re.compile(r"\bintern(?:s|ship|ships)?\b", re.I)


def _job_type(raw):
    title = raw.get("job_title") or ""
    if INTERN_WORD.search(title):
        return "Internship"
    for name in raw.get("job_employment_types") or []:
        if name in JOB_TYPES:
            return JOB_TYPES[name]
    return None

log = logging.getLogger(__name__)


def _posted_date(raw: dict[str, Any]) -> date | None:
    value = raw.get("job_posted_at_datetime_utc")
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def _stipend(raw: dict[str, Any]) -> str | None:
    text = raw.get("job_salary_string")
    if text:
        return str(text)
    values = [
        v for v in (raw.get("job_min_salary"), raw.get("job_max_salary")) if v is not None
    ]
    if not values:
        return None
    amount = "-".join(str(v) for v in sorted(set(values)))
    period = raw.get("job_salary_period")
    return f"{amount} per {str(period).lower()}" if period else amount


def normalize(raw: dict[str, Any]) -> Internship | None:
    stipend = _stipend(raw)
    try:
        return Internship(
            title=raw.get("job_title"),
            company=raw.get("employer_name"),
            location=raw.get("job_location"),
            work_mode=WorkMode.REMOTE if raw.get("job_is_remote") else None,
            is_paid=True if stipend else None,
            stipend=stipend,
            posted_date=_posted_date(raw),
            url=raw.get("job_apply_link"),
            source=raw.get("job_publisher") or "unknown",
            job_type=_job_type(raw),
        )
    except ValidationError as exc:
        field = exc.errors()[0]["loc"]
        log.warning("skipping job %s: bad field %s", str(raw.get("job_id"))[:12], field)
        return None
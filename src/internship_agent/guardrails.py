import logging
import re

from internship_agent.schemas import Extraction

log = logging.getLogger(__name__)

DEADLINE_WORDS = (
    "last date", "last day", "apply by", "apply before", "apply till",
    "apply until", "deadline", "closing date", "closes on", "applications close",
)
PAID_WORDS = ("stipend", "salary", "paid", "ctc", "compensation", "₹", "inr", "rs.")
UNPAID_WORDS = ("unpaid", "no stipend", "not paid", "without stipend")
MODE_WORDS = {
    "onsite": ("office", "onsite", "on-site", "on site"),
    "remote": ("remote", "work from home", "wfh"),
    "hybrid": ("hybrid",),
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _has_any(text: str, words: tuple[str, ...]) -> bool:
    return any(word in text for word in words)


def _evidence_lines(evidence: str | None, description: str) -> list[str]:
    """Lines of the posting that contain the evidence phrase (lowercase)."""
    if not evidence or not evidence.strip():
        return []
    needle = _norm(evidence)
    lines = (_norm(line) for line in description.splitlines())
    return [line for line in lines if needle in line]


def _reason_to_drop(
    field: str, value: object, evidence: str | None, description: str
) -> str | None:
    """Return the reason to drop the fact, or None if the fact is supported."""
    lines = _evidence_lines(evidence, description)
    if not lines:
        return "evidence missing or not found in the text"
    ev = _norm(evidence or "")

    if field == "last_date" and not any(_has_any(line, DEADLINE_WORDS) for line in lines):
        return "no deadline word on the same line as the date"
    if field == "work_mode" and not _has_any(ev, MODE_WORDS.get(str(value), ())):
        return "evidence does not match the work mode"
    if field == "stipend" and not any(ch.isdigit() for ch in ev):
        return "no number in the stipend evidence"
    if field == "is_paid":
        if value is True and (not _has_any(ev, PAID_WORDS) or _has_any(ev, UNPAID_WORDS)):
            return "evidence does not show a paid internship"
        if value is False and not _has_any(ev, UNPAID_WORDS):
            return "evidence does not show an unpaid internship"
    return None


def verify_extraction(extraction: Extraction, description: str) -> Extraction:
    data = extraction.model_dump(mode="json")
    for field in ("work_mode", "is_paid", "stipend", "last_date"):
        value = data[field]
        if value is None:
            continue
        reason = _reason_to_drop(field, value, data[f"{field}_evidence"], description or "")
        if reason:
            log.info("guardrail dropped %s=%r: %s", field, value, reason)
            data[field] = None
            data[f"{field}_evidence"] = None
    return Extraction.model_validate(data)
import logging
import re
from datetime import date
from typing import Any

from internship_agent.state import AgentState

log = logging.getLogger(__name__)

SKIP_WORDS = {"intern", "interns", "internship", "internships", "trainee", "and", "the", "in", "for", "of"}
INTERN_TITLE = re.compile(
    r"\b(?:intern|interns|internship|internships|trainee|apprentice|apprenticeship)\b", re.I
)


def designation_tokens(designation: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", designation.lower())
    return [w for w in words if w not in SKIP_WORDS]


def _word_in_title(token: str, title: str) -> bool:
    if len(token) <= 4:  # short words must match fully: "ai", "data", "web"
        pattern = rf"\b{re.escape(token)}\b"
    else:  # "science" and "scientist" both start with "scien"
        pattern = rf"\b{re.escape(token[:5])}"
    return re.search(pattern, title, re.I) is not None


def reason_to_drop(row: dict[str, Any], tokens: list[str], today: date) -> str | None:
    title = row.get("title") or ""
    if not INTERN_TITLE.search(title):
        return "title does not say internship"
    missing = [t for t in tokens if not _word_in_title(t, title)]
    if missing:
        return f"title does not match designation (missing: {', '.join(missing)})"
    last_date = row.get("last_date")
    if last_date and date.fromisoformat(last_date) < today:
        return "apply date is in the past"
    return None


def screen_node(state: AgentState) -> dict[str, Any]:
    tokens = designation_tokens(state["designation"])
    today = date.today()
    kept: list[dict[str, Any]] = []
    for row in state["rows"]:
        reason = reason_to_drop(row, tokens, today)
        if reason:
            log.info("screen dropped %r: %s", (row.get("title") or "")[:50], reason)
        else:
            kept.append(row)
    log.info("screen node: kept %d of %d", len(kept), len(state["rows"]))
    return {"rows": kept, "stats": {**state.get("stats", {}), "after_screen": len(kept)}}
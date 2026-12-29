import logging
import re
from datetime import date, timedelta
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

def reason_to_drop(row, tokens, today, job_type="internship", max_age_days=None):
    title = row.get("title") or ""

    if job_type == "internship" and not INTERN_TITLE.search(title):
        return "title does not say internship"
    if job_type == "job" and row.get("job_type") == "Internship":
        return "this is an internship, and you asked for jobs"

    missing = []
    for token in tokens:
        if not _word_in_title(token, title):
            missing.append(token)
    if missing:
        return "title does not match designation (missing: " + ", ".join(missing) + ")"

    last_date = row.get("last_date")
    if last_date and date.fromisoformat(last_date) < today:
        return "apply date is in the past"

    posted_date = row.get("posted_date")
    if max_age_days and posted_date:
        oldest = today - timedelta(days=max_age_days)
        if date.fromisoformat(posted_date) < oldest:
            return "posted more than " + str(max_age_days) + " days ago"

    return None


def screen_node(state):
    tokens = designation_tokens(state["designation"])
    job_type = state.get("job_type", "internship")
    max_age_days = state.get("days")
    today = date.today()

    kept = []
    for row in state["rows"]:
        reason = reason_to_drop(row, tokens, today, job_type, max_age_days)
        if reason:
            log.info("screen dropped %r: %s", (row.get("title") or "")[:50], reason)
        else:
            kept.append(row)

    log.info("screen node: kept %d of %d", len(kept), len(state["rows"]))
    stats = dict(state.get("stats", {}))
    stats["after_screen"] = len(kept)
    return {"rows": kept, "stats": stats}
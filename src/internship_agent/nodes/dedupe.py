import logging
import re
from typing import Any

from internship_agent.state import AgentState

log = logging.getLogger(__name__)

COMPANY_NOISE = {"pvt", "ltd", "private", "limited", "llp", "inc", "co"}
DETAIL_FIELDS = ("location", "work_mode", "is_paid", "stipend", "last_date")


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _company_key(company: str | None) -> str:
    return " ".join(w for w in _words(company or "") if w not in COMPANY_NOISE)


def _title_key(title: str | None) -> str:
    title = title or ""
    # "Data Science Internship in Pune, Surat" -> "Data Science Internship"
    base = re.split(r"\s+(?:in|at)\s+", title, maxsplit=1, flags=re.I)[0]
    chosen = base if len(_words(base)) >= 2 else title  # keep "Internship in Data Science"
    return " ".join(_words(chosen))


def _score(row: dict[str, Any]) -> tuple[int, str]:
    filled = sum(row.get(field) is not None for field in DETAIL_FIELDS)
    return filled, row.get("posted_date") or ""


def dedupe_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    best: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        key = (_company_key(row.get("company")), _title_key(row.get("title")))
        if key not in best or _score(row) > _score(best[key]):
            best[key] = row
    return list(best.values())


def dedupe_node(state: AgentState) -> dict[str, Any]:
    unique = dedupe_rows(state["rows"])
    log.info("dedupe node: %d -> %d rows", len(state["rows"]), len(unique))
    return {"rows": unique, "stats": {**state.get("stats", {}), "after_dedupe": len(unique)}}
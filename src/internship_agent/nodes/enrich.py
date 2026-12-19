import logging
from typing import Any

from internship_agent.guardrails import verify_extraction
from internship_agent.nodes.rules import rules_extract
from internship_agent.normalize import normalize
from internship_agent.schemas import Internship
from internship_agent.state import AgentState

log = logging.getLogger(__name__)

FIELDS = ("work_mode", "is_paid", "stipend", "last_date")


def enrich_job(raw: dict[str, Any]) -> Internship | None:
    base = normalize(raw)
    if base is None:
        return None
    description = raw.get("job_description") or ""
    facts = verify_extraction(rules_extract(description), description)
    updates = {
        field: getattr(facts, field)
        for field in FIELDS
        if getattr(base, field) is None and getattr(facts, field) is not None
    }
    return base.model_copy(update=updates)


def enrich_node(state: AgentState) -> dict[str, Any]:
    rows = []
    for raw in state["raw_jobs"]:
        internship = enrich_job(raw)
        if internship is not None:
            rows.append(internship.model_dump(mode="json"))
    stats = {"raw": len(state["raw_jobs"]), "valid": len(rows)}
    log.info("enrich node: %s", stats)
    return {"rows": rows, "stats": stats}
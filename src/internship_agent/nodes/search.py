import logging
from typing import Any

from internship_agent.state import AgentState
from internship_agent.tools.jsearch import search_internships

log = logging.getLogger(__name__)


def search_node(state: AgentState) -> dict[str, Any]:
    jobs = search_internships(state["designation"], state.get("location") or "India")
    log.info("search node: %d raw jobs", len(jobs))
    return {"raw_jobs": jobs}
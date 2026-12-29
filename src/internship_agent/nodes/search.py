import logging

from internship_agent.tools.jsearch import search_postings

log = logging.getLogger(__name__)


def search_node(state):
    jobs = search_postings(
        state["designation"],
        state.get("location") or "India",
        state.get("job_type", "internship"),
        state.get("days", 30),
    )
    log.info("search node: %d raw jobs", len(jobs))
    return {"raw_jobs": jobs}
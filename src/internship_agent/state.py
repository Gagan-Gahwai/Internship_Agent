from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    designation: str                # input
    location: str | None            # input
    raw_jobs: list[dict[str, Any]]  # filled by the search node
    rows: list[dict[str, Any]]      # filled by the enrich node
    stats: dict[str, int]           # small numbers for logs and tests
    output_path: str                # filled by the save node
    job_type: str
    days: int
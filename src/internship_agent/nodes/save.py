import logging
from datetime import date
from typing import Any

from internship_agent.config import get_settings
from internship_agent.excel_store import upsert
from internship_agent.state import AgentState

log = logging.getLogger(__name__)


def save_node(state: AgentState) -> dict[str, Any]:
    if not state.get("rows"):
        log.info("save node: no rows to save")
        return {}
    settings = get_settings()
    path = settings.data_dir / settings.output_filename
    sheet_stats, saved_to = upsert(path, state["rows"], date.today())
    log.info("save node: %s -> %s", sheet_stats, saved_to)
    stats = {**state.get("stats", {}), **{f"sheet_{k}": v for k, v in sheet_stats.items()}}
    return {"stats": stats, "output_path": str(saved_to)}
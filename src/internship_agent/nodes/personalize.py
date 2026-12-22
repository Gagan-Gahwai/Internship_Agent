import logging

from internship_agent.memory import load_memory
from internship_agent.nodes.dedupe import company_key

log = logging.getLogger(__name__)

VAGUE_LOCATIONS = ["india", "anywhere", "remote"]


def is_blocked(company, blocked_keys):
    row_key = " " + company_key(company) + " "
    for blocked in blocked_keys:
        if " " + blocked + " " in row_key:
            return True
    return False


def reason_to_hide(row, preferences, blocked_keys):
    if is_blocked(row.get("company"), blocked_keys):
        return "company is in the not-interested list"

    work_mode = row.get("work_mode")
    allowed_modes = preferences["work_modes"]
    if allowed_modes and work_mode is not None and work_mode not in allowed_modes:
        return "work mode " + work_mode + " is not in your preferences"

    if preferences["paid_only"] and row.get("is_paid") is False:
        return "unpaid, and you want paid only"

    wanted_locations = preferences["locations"]
    location = row.get("location")
    if wanted_locations and location and work_mode != "remote":
        if location.strip().lower() not in VAGUE_LOCATIONS:
            found = False
            for wanted in wanted_locations:
                if wanted.lower() in location.lower():
                    found = True
            if not found:
                return "location " + location + " is not in your preferences"

    return None


def personalize_node(state):
    memory = load_memory()
    preferences = memory["preferences"]

    blocked_keys = []
    for name in memory["blocked_companies"]:
        key = company_key(name)
        if key:
            blocked_keys.append(key)

    kept = []
    for row in state["rows"]:
        reason = reason_to_hide(row, preferences, blocked_keys)
        if reason:
            log.info("personalize hid %r: %s", (row.get("title") or "")[:50], reason)
        else:
            kept.append(row)

    log.info("personalize node: kept %d of %d", len(kept), len(state["rows"]))
    stats = dict(state.get("stats", {}))
    stats["after_personalize"] = len(kept)
    return {"rows": kept, "stats": stats}
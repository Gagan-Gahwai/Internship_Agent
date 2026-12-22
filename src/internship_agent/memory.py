import json

from internship_agent.config import get_settings
from internship_agent.nodes.dedupe import company_key

MEMORY_FILENAME = "memory.json"


def default_memory():
    return {
        "preferences": {
            "locations": [],
            "work_modes": [],
            "paid_only": False,
        },
        "blocked_companies": [],
    }


def memory_path():
    return get_settings().data_dir / MEMORY_FILENAME


def load_memory():
    memory = default_memory()
    path = memory_path()
    if not path.exists():
        return memory

    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise RuntimeError("data/memory.json is broken. Fix it or delete the file.")

    saved_preferences = saved.get("preferences", {})
    for key in memory["preferences"]:
        if key in saved_preferences:
            memory["preferences"][key] = saved_preferences[key]
    memory["blocked_companies"] = saved.get("blocked_companies", [])
    return memory


def save_memory(memory):
    path = memory_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(memory, indent=2, ensure_ascii=False), encoding="utf-8")


def block_company(memory, name):
    key = company_key(name)
    if key == "":
        return False
    for existing in memory["blocked_companies"]:
        if company_key(existing) == key:
            return False
    memory["blocked_companies"].append(name)
    return True


def unblock_company(memory, name):
    key = company_key(name)
    kept = []
    for existing in memory["blocked_companies"]:
        if company_key(existing) != key:
            kept.append(existing)
    removed = len(kept) != len(memory["blocked_companies"])
    memory["blocked_companies"] = kept
    return removed
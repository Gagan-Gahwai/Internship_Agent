import json

from internship_agent.config import get_settings


class BudgetExceededError(RuntimeError):
    pass


def usage_path():
    return get_settings().data_dir / "usage.json"


def month_name(today):
    return today.strftime("%Y-%m")


def load_usage(path):
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise RuntimeError("data/usage.json is broken. Fix it or delete the file.")


def requests_this_month(path, today):
    return load_usage(path).get(month_name(today), 0)


def set_requests(path, today, count):
    usage = load_usage(path)
    usage[month_name(today)] = count
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(usage, indent=2), encoding="utf-8")


def add_request(path, today):
    count = requests_this_month(path, today) + 1
    set_requests(path, today, count)
    return count


def check_budget(path, today, limit):
    used = requests_this_month(path, today)
    if used >= limit:
        raise BudgetExceededError(
            "Monthly API limit reached: "
            + str(used)
            + " of "
            + str(limit)
            + " requests used. Wait for next month, or raise INTERN_MONTHLY_REQUEST_LIMIT."
        )
    return used
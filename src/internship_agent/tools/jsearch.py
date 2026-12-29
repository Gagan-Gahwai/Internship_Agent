import logging
from typing import Any
from datetime import date
from internship_agent.usage import BudgetExceededError, add_request, check_budget, usage_path

import httpx
from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

from internship_agent.cache import cached_call, make_key
from internship_agent.config import get_settings

log = logging.getLogger(__name__)

URL = "https://jsearch.p.rapidapi.com/search-v2"


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, httpx.TransportError):  # network error, timeout
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in (429, 500, 502, 503, 504)
    return False


@retry(
    retry=retry_if_exception(_is_retryable),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    reraise=True,
)
def _fetch(params: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    api_key = settings.rapidapi_key.get_secret_value()
    if not api_key:
        raise RuntimeError("INTERN_RAPIDAPI_KEY is not set in .env")

    headers = {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": "jsearch.p.rapidapi.com",
    }
    check_budget(usage_path(), date.today(), settings.monthly_request_limit)

    response = httpx.get(
        URL,
        headers=headers,
        params=params,
        timeout=settings.request_timeout_seconds,
    )
    response.raise_for_status()
    used = add_request(usage_path(), date.today())
    log.info("API requests used this month: %d of %d", used, settings.monthly_request_limit)
    return response.json()

def _extract_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    data = payload.get("data")
    if isinstance(data, dict):  # new shape: {"jobs": [...], "cursor": "..."}
        return data.get("jobs", [])
    if isinstance(data, list):  # old shape
        return data
    log.warning("unexpected response shape: data is %s", type(data).__name__)
    return []

def get_next_cursor(payload):
    data = payload.get("data")
    if isinstance(data, dict):
        return data.get("cursor")
    return None

def days_to_filter(days):
    if days <= 1:
        return "today"
    if days <= 3:
        return "3days"
    if days <= 7:
        return "week"
    return "month"


def search_postings(designation, location="India", job_type="internship", days=30, max_pages=None):
    if max_pages is None:
        max_pages = get_settings().max_pages

    if job_type == "internship":
        query = designation + " internship in " + location
        employment_types = "INTERN"
    elif job_type == "job":
        query = designation + " job in " + location
        employment_types = "FULLTIME,PARTTIME,CONTRACTOR"
    else:
        query = designation + " in " + location
        employment_types = "FULLTIME,PARTTIME,CONTRACTOR,INTERN"

    all_jobs = []
    cursor = None

    for page_number in range(1, max_pages + 1):
        params = {
            "query": query,
            "num_pages": 1,
            "country": "in",
            "date_posted": days_to_filter(days),
            "employment_types": employment_types,
        }
        if cursor is None:
            params["page"] = 1
        else:
            params["cursor"] = cursor

        key = make_key("jsearch", **params)

        try:
            payload = cached_call(key, lambda: _fetch(params))
        except (httpx.HTTPError, BudgetExceededError):
            if page_number == 1:
                raise
            log.warning("page %d failed, keeping the jobs we already have", page_number)
            break

        page_jobs = _extract_jobs(payload)
        all_jobs.extend(page_jobs)
        log.info("page %d: %d jobs", page_number, len(page_jobs))

        cursor = get_next_cursor(payload)
        if not cursor or not page_jobs:
            break

    return all_jobs


def search_internships(designation, location="India", max_pages=None):
    return search_postings(designation, location, "internship", 30, max_pages)
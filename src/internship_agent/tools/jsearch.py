import logging
from typing import Any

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
    response = httpx.get(
        URL,
        headers=headers,
        params=params,
        timeout=settings.request_timeout_seconds,
    )
    response.raise_for_status()
    return response.json()

def _extract_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    data = payload.get("data")
    if isinstance(data, dict):  # new shape: {"jobs": [...], "cursor": "..."}
        return data.get("jobs", [])
    if isinstance(data, list):  # old shape
        return data
    log.warning("unexpected response shape: data is %s", type(data).__name__)
    return []

def search_internships(
    designation: str, location: str = "India", page: int = 1
) -> list[dict[str, Any]]:
    params = {
        "query": f"{designation} internship in {location}",
        "page": page,
        "num_pages": 1,
        "country": "in",
        "date_posted": "month",
        "employment_types": "INTERN",
    }
    key = make_key("jsearch", **params)
    payload = cached_call(key, lambda: _fetch(params))

    return _extract_jobs(payload)
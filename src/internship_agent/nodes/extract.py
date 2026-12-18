import hashlib
import logging
from datetime import date
from typing import Any

from langchain_core.exceptions import OutputParserException
from pydantic import ValidationError

from internship_agent.cache import cached_call, make_key
from internship_agent.config import get_settings
from internship_agent.llm import get_llm
from internship_agent.prompts import PROMPT_VERSION, extraction_prompt
from internship_agent.schemas import Extraction

log = logging.getLogger(__name__)


def extract_fields(title: str, company: str, description: str) -> Extraction:
    settings = get_settings()
    text = (description or "")[: settings.max_description_chars]
    if not text.strip():
        return Extraction()

    key = make_key(
        "extract",
        model=settings.llm_model,
        prompt=PROMPT_VERSION,
        text=hashlib.sha256(text.encode()).hexdigest(),
    )

    def _run() -> dict[str, Any]:
        llm = get_llm().with_structured_output(Extraction, method="json_schema")
        chain = extraction_prompt | llm
        result = chain.invoke(
            {
                "today": date.today().isoformat(),
                "title": title,
                "company": company,
                "description": text,
            }
        )
        return result.model_dump(mode="json")

    try:
        data = cached_call(key, _run, ttl=settings.extraction_cache_ttl_seconds)
        return Extraction.model_validate(data)
    except (ValidationError, OutputParserException) as exc:
        log.warning("extraction failed for %r: %s", title[:40], type(exc).__name__)
        return Extraction()
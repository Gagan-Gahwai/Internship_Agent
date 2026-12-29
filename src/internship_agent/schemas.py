# src/internship_agent/schemas.py
from datetime import date
from enum import Enum
from pydantic import BaseModel, Field, HttpUrl

class WorkMode(str, Enum):
    ONSITE = "onsite"
    REMOTE = "remote"
    HYBRID = "hybrid"

class Internship(BaseModel):
    title: str
    company: str
    location: str | None = None
    work_mode: WorkMode | None = None
    is_paid: bool | None = None
    stipend: str | None = Field(None, description="e.g. 'INR 10000/month'")
    posted_date: date | None = None
    last_date: date | None = None
    url: HttpUrl
    source: str
    job_type: str | None = None


class Extraction(BaseModel):
    """Facts the LLM reads from the posting text. Every field is optional."""

    work_mode: WorkMode | None = Field(None, description="onsite, remote or hybrid, only if stated")
    work_mode_evidence: str | None = Field(None, description="exact phrase from the text")
    is_paid: bool | None = Field(None, description="true if a stipend is paid, false if unpaid, null if not stated")
    is_paid_evidence: str | None = Field(None, description="exact phrase from the text")
    stipend: str | None = Field(None, description="amount as written in the text")
    stipend_evidence: str | None = Field(None, description="exact phrase from the text")
    last_date: date | None = Field(None, description="last date to APPLY (YYYY-MM-DD), not interview or start date")
    last_date_evidence: str | None = Field(None, description="exact phrase from the text")
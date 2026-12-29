from internship_agent.normalize import normalize

RAW = {
    "job_title": "AI Engineer",
    "employer_name": "Alpha Labs",
    "job_apply_link": "https://example.com/job",
    "job_employment_types": ["FULLTIME"],
}


def test_full_time_job_type():
    assert normalize(RAW).job_type == "Full-time"


def test_intern_in_title_wins_over_the_api_field():
    raw = dict(RAW)
    raw["job_title"] = "AI Engineer Intern"
    assert normalize(raw).job_type == "Internship"
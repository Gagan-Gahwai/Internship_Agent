from datetime import date

from internship_agent.nodes.screen import designation_tokens, reason_to_drop

TODAY = date(2026, 12, 22)


def test_designation_tokens_remove_filler_words():
    assert designation_tokens("AI Engineer") == ["ai", "engineer"]
    assert designation_tokens("Data Science Intern") == ["data", "science"]


def test_matching_title_is_kept():
    row = {"title": "AI Engineer Intern"}
    assert reason_to_drop(row, ["ai", "engineer"], TODAY) is None


def test_title_without_internship_is_dropped():
    row = {"title": "AI Engineer"}
    reason = reason_to_drop(row, ["ai", "engineer"], TODAY)
    assert reason == "title does not say internship"


def test_other_role_is_dropped():
    row = {"title": "Software Developer Intern"}
    reason = reason_to_drop(row, ["ai", "engineer"], TODAY)
    assert reason is not None
    assert "match designation" in reason


def test_scientist_matches_science():
    row = {"title": "Data Science Intern"}
    tokens = designation_tokens("Data Scientist")
    assert reason_to_drop(row, tokens, TODAY) is None


def test_past_apply_date_is_dropped():
    row = {"title": "AI Engineer Intern", "last_date": "2020-01-01"}
    reason = reason_to_drop(row, ["ai", "engineer"], TODAY)
    assert reason == "apply date is in the past"


def test_future_apply_date_is_kept():
    row = {"title": "AI Engineer Intern", "last_date": "2027-01-01"}
    assert reason_to_drop(row, ["ai", "engineer"], TODAY) is None

def test_job_mode_does_not_need_internship_in_title():
    row = {"title": "AI Engineer", "job_type": "Full-time"}
    assert reason_to_drop(row, ["ai", "engineer"], TODAY, "job") is None


def test_job_mode_drops_internships():
    row = {"title": "AI Engineer Intern", "job_type": "Internship"}
    reason = reason_to_drop(row, ["ai", "engineer"], TODAY, "job")
    assert reason == "this is an internship, and you asked for jobs"


def test_old_posting_is_dropped():
    row = {"title": "AI Engineer", "posted_date": "2026-12-01"}
    reason = reason_to_drop(row, ["ai", "engineer"], TODAY, "job", 7)
    assert reason == "posted more than 7 days ago"


def test_recent_posting_is_kept():
    row = {"title": "AI Engineer", "posted_date": "2026-12-20"}
    assert reason_to_drop(row, ["ai", "engineer"], TODAY, "job", 7) is None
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
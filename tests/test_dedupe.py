from internship_agent.nodes.dedupe import company_key, dedupe_rows


def test_company_key_removes_noise_words():
    assert company_key("Maxgen Technologies Pvt. Ltd.") == "maxgen technologies"
    assert company_key("MAXGEN TECHNOLOGIES PRIVATE LIMITED") == "maxgen technologies"


def test_company_key_handles_none():
    assert company_key(None) == ""


def test_same_job_in_many_cities_becomes_one_row():
    rows = [
        {"company": "MAXGEN TECHNOLOGIES PRIVATE LIMITED", "title": "DATA SCIENCE INTERNSHIP IN AHMEDABAD"},
        {"company": "Maxgen technologies Pvt. Ltd.", "title": "Data Science Internship in Pune, Solapur", "location": "Pune"},
        {"company": "Maxgen Technologies Private Limited", "title": "DATA SCIENCE INTERNSHIP AT AHMEDABAD"},
    ]
    result = dedupe_rows(rows)
    assert len(result) == 1
    assert result[0]["location"] == "Pune"


def test_different_roles_of_one_company_are_kept():
    rows = [
        {"company": "Alpha Labs", "title": "Data Science Internship"},
        {"company": "Alpha Labs", "title": "Web Development Internship"},
    ]
    assert len(dedupe_rows(rows)) == 2


def test_newest_posting_wins_when_details_are_equal():
    rows = [
        {"company": "Alpha Labs", "title": "Data Science Internship", "posted_date": "2026-12-01"},
        {"company": "Alpha Labs", "title": "Data Science Internship", "posted_date": "2026-12-10"},
    ]
    result = dedupe_rows(rows)
    assert len(result) == 1
    assert result[0]["posted_date"] == "2026-12-10"
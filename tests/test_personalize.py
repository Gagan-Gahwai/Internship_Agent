from internship_agent.nodes.personalize import is_blocked, reason_to_hide


def make_preferences(locations=None, work_modes=None, paid_only=False):
    return {
        "locations": locations or [],
        "work_modes": work_modes or [],
        "paid_only": paid_only,
    }


def test_blocked_company_matches_whole_words():
    assert is_blocked("Maxgen Technologies Pvt. Ltd.", ["maxgen"]) is True
    assert is_blocked("Maxgen Technologies", ["maxgen technologies"]) is True
    assert is_blocked("Spain Labs", ["ai"]) is False
    assert is_blocked(None, ["maxgen"]) is False


def test_empty_preferences_hide_nothing():
    row = {"company": "Alpha", "work_mode": "onsite", "is_paid": False, "location": "Pune"}
    assert reason_to_hide(row, make_preferences(), []) is None


def test_blocked_company_is_hidden():
    row = {"company": "Maxgen Technologies"}
    reason = reason_to_hide(row, make_preferences(), ["maxgen"])
    assert reason == "company is in the not-interested list"


def test_wrong_work_mode_is_hidden():
    row = {"company": "Alpha", "work_mode": "onsite"}
    preferences = make_preferences(work_modes=["remote", "hybrid"])
    reason = reason_to_hide(row, preferences, [])
    assert reason == "work mode onsite is not in your preferences"


def test_unknown_work_mode_is_kept():
    row = {"company": "Alpha", "work_mode": None}
    preferences = make_preferences(work_modes=["remote"])
    assert reason_to_hide(row, preferences, []) is None


def test_unpaid_is_hidden_only_when_paid_only_is_on():
    row = {"company": "Alpha", "is_paid": False}
    on = make_preferences(paid_only=True)
    off = make_preferences(paid_only=False)
    assert reason_to_hide(row, on, []) == "unpaid, and you want paid only"
    assert reason_to_hide(row, off, []) is None


def test_unknown_paid_status_is_kept():
    row = {"company": "Alpha", "is_paid": None}
    assert reason_to_hide(row, make_preferences(paid_only=True), []) is None


def test_other_city_is_hidden():
    row = {"company": "Alpha", "work_mode": "onsite", "location": "Pune, Maharashtra"}
    preferences = make_preferences(locations=["Bengaluru", "Bangalore"])
    reason = reason_to_hide(row, preferences, [])
    assert reason == "location Pune, Maharashtra is not in your preferences"


def test_matching_city_is_kept():
    row = {"company": "Alpha", "work_mode": "onsite", "location": "Bengaluru, Karnataka"}
    preferences = make_preferences(locations=["Bengaluru", "Bangalore"])
    assert reason_to_hide(row, preferences, []) is None


def test_vague_location_and_remote_jobs_are_kept():
    preferences = make_preferences(locations=["Bengaluru"])
    vague = {"company": "Alpha", "location": "India"}
    remote = {"company": "Alpha", "work_mode": "remote", "location": "Pune"}
    assert reason_to_hide(vague, preferences, []) is None
    assert reason_to_hide(remote, preferences, []) is None  
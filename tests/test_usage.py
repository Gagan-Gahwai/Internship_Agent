from datetime import date

import pytest

from internship_agent.usage import (
    BudgetExceededError,
    add_request,
    check_budget,
    requests_this_month,
    set_requests,
)

DAY = date(2026, 12, 22)


def test_new_month_starts_at_zero(tmp_path):
    path = tmp_path / "usage.json"
    assert requests_this_month(path, DAY) == 0


def test_add_request_counts_up(tmp_path):
    path = tmp_path / "usage.json"
    assert add_request(path, DAY) == 1
    assert add_request(path, DAY) == 2
    assert requests_this_month(path, DAY) == 2


def test_each_month_has_its_own_count(tmp_path):
    path = tmp_path / "usage.json"
    set_requests(path, DAY, 50)
    assert requests_this_month(path, date(2027, 1, 5)) == 0


def test_budget_check_passes_below_limit(tmp_path):
    path = tmp_path / "usage.json"
    set_requests(path, DAY, 9)
    assert check_budget(path, DAY, 10) == 9


def test_budget_check_stops_at_limit(tmp_path):
    path = tmp_path / "usage.json"
    set_requests(path, DAY, 10)
    with pytest.raises(BudgetExceededError):
        check_budget(path, DAY, 10)
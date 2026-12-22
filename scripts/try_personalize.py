from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging
from internship_agent.nodes.personalize import personalize_node

ROWS = [
    {"title": "1 blocked company", "company": "Maxgen Technologies Pvt. Ltd.", "work_mode": None, "is_paid": None, "location": "Pune"},
    {"title": "2 onsite in Pune", "company": "Alpha Labs", "work_mode": "onsite", "is_paid": None, "location": "Pune"},
    {"title": "3 unpaid remote", "company": "Beta AI", "work_mode": "remote", "is_paid": False, "location": "Anywhere"},
    {"title": "4 hybrid in Hyderabad", "company": "Gamma Corp", "work_mode": "hybrid", "is_paid": None, "location": "Hyderabad, Telangana"},
    {"title": "5 nothing known", "company": "Delta Works", "work_mode": None, "is_paid": None, "location": None},
    {"title": "6 hybrid in Pune", "company": "Epsilon", "work_mode": "hybrid", "is_paid": True, "location": "Pune, Maharashtra"},
    {"title": "7 remote in Delhi", "company": "Zeta Soft", "work_mode": "remote", "is_paid": None, "location": "Delhi"},
]


def main():
    setup_logging(get_settings().log_level)
    result = personalize_node({"rows": ROWS})
    print()
    print("kept:")
    for row in result["rows"]:
        print("  ", row["title"])


if __name__ == "__main__":
    main()
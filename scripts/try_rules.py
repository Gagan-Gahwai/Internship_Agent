from internship_agent.config import get_settings
from internship_agent.guardrails import verify_extraction
from internship_agent.logging_setup import setup_logging
from internship_agent.nodes.rules import rules_extract
from internship_agent.tools.jsearch import search_internships

FIELDS = ("work_mode", "is_paid", "stipend", "last_date")


def main() -> None:
    setup_logging(get_settings().log_level)
    jobs = search_internships("Data Science")
    found = dict.fromkeys(FIELDS, 0)
    for job in jobs:
        description = job.get("job_description") or ""
        checked = verify_extraction(rules_extract(description), description)
        data = checked.model_dump(mode="json")
        values = {field: data[field] for field in FIELDS}
        for field, value in values.items():
            if value is not None:
                found[field] += 1
        print(f"{(job.get('job_title') or '')[:40]:40} | {values}")
    print(f"\nFields found in {len(jobs)} jobs: {found}")


if __name__ == "__main__":
    main()
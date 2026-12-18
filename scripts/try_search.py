from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging
from internship_agent.tools.jsearch import search_internships


def main() -> None:
    setup_logging(get_settings().log_level)
    jobs = search_internships("AI Engineer")
    print(f"Found {len(jobs)} jobs")
    for job in jobs:
        print("-", job.get("job_title"), "|", job.get("employer_name"))

    if jobs:
        print("\nFields of the first job:")
        for key, value in jobs[0].items():
            if key != "job_description":
                print(f"  {key}: {str(value)[:80]}")
        print("  description length:", len(jobs[0].get("job_description") or ""))


if __name__ == "__main__":
    main()
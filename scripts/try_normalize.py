from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging
from internship_agent.normalize import normalize
from internship_agent.tools.jsearch import search_internships


def main() -> None:
    setup_logging(get_settings().log_level)
    raw_jobs = search_internships("Data Science")
    rows = [row for row in (normalize(job) for job in raw_jobs) if row is not None]
    print(f"{len(rows)} of {len(raw_jobs)} jobs are valid\n")
    for row in rows:
        print(row.model_dump_json(exclude={"url"}))


if __name__ == "__main__":
    main()
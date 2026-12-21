import json
import sys

from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging
from internship_agent.tools.jsearch import search_internships


def main():
    settings = get_settings()
    setup_logging(settings.log_level)

    designations = sys.argv[1:]
    if not designations:
        designations = ["AI Engineer", "Data Science"]

    folder = settings.data_dir / "golden"
    postings_folder = folder / "postings"
    postings_folder.mkdir(parents=True, exist_ok=True)

    labels_path = folder / "labels.json"
    if labels_path.exists():
        labels = json.loads(labels_path.read_text(encoding="utf-8"))
    else:
        labels = {}

    seen_ids = set()
    for case in labels.values():
        seen_ids.add(case["job_id"])

    new_count = 0
    for designation in designations:
        jobs = search_internships(designation)
        for job in jobs:
            job_id = job.get("job_id")
            description = job.get("job_description") or ""
            if not job_id or job_id in seen_ids or not description.strip():
                continue
            seen_ids.add(job_id)
            case_name = "job" + str(len(labels) + 1).zfill(3)
            posting_path = postings_folder / (case_name + ".txt")
            posting_path.write_text(description, encoding="utf-8")
            labels[case_name] = {
                "job_id": job_id,
                "title": job.get("job_title"),
                "company": job.get("employer_name"),
                "work_mode": "TODO",
                "is_paid": "TODO",
                "stipend": "TODO",
                "last_date": "TODO",
            }
            new_count += 1

    labels_path.write_text(json.dumps(labels, indent=2, ensure_ascii=False), encoding="utf-8")
    print("new cases:", new_count, "| total cases:", len(labels))
    print("posting files:", postings_folder)
    print("labels file:", labels_path)


if __name__ == "__main__":
    main()
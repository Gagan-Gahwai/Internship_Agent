import re

from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging
from internship_agent.tools.jsearch import search_internships

GROUPS = {
    "PAY": re.compile(r"stipend|salary|ctc|compensation|\bpaid\b|₹|\binr\b|\brs\b\.?|\blpa\b", re.I),
    "DATE": re.compile(r"apply|deadline|last date|last day|closing|closes|valid till", re.I),
    "MODE": re.compile(r"remote|hybrid|work from|office|on[\s-]?site|\bwfh\b|work mode", re.I),
}


def main() -> None:
    setup_logging(get_settings().log_level)
    jobs = search_internships("Data Science")
    for number, job in enumerate(jobs, start=1):
        print(f"\n=== {number}. {(job.get('job_title') or '')[:50]}")
        text = job.get("job_description") or ""
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for name, pattern in GROUPS.items():
            for line in [line for line in lines if pattern.search(line)][:2]:
                print(f"  [{name}] {line[:120]}")
        print(f"  ({len(lines)} lines in total)")


if __name__ == "__main__":
    main()
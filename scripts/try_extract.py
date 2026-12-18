from internship_agent.config import get_settings
from internship_agent.guardrails import verify_extraction
from internship_agent.logging_setup import setup_logging
from internship_agent.nodes.extract import extract_fields
from internship_agent.tools.jsearch import search_internships


def main() -> None:
    setup_logging(get_settings().log_level)
    jobs = search_internships("AI Engineer")
    for job in jobs[:3]:
        description = job.get("job_description", "")
        raw = extract_fields(
            job.get("job_title", ""), job.get("employer_name", ""), description
        )
        checked = verify_extraction(raw, description)
        print("\n###", job.get("job_title"))
        print("LLM said :", raw.model_dump_json(exclude_none=True))
        print("Verified :", checked.model_dump_json(exclude_none=True))


if __name__ == "__main__":
    main()
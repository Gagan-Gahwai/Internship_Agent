import json

from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging
from internship_agent.tools.jsearch import search_internships


def main() -> None:
    setup_logging(get_settings().log_level)
    data = search_internships("Data Science")
    print("type:", type(data).__name__)
    if isinstance(data, dict):
        for key, value in data.items():
            print("key:", key, "| type:", type(value).__name__)
    print(json.dumps(data, indent=2, default=str)[:3000])


if __name__ == "__main__":
    main()
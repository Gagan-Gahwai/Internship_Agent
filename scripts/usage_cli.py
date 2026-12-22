import sys
from datetime import date

from internship_agent.config import get_settings
from internship_agent.usage import requests_this_month, set_requests, usage_path


def main():
    settings = get_settings()
    today = date.today()
    path = usage_path()
    arguments = sys.argv[1:]

    if len(arguments) == 2 and arguments[0] == "set":
        if not arguments[1].isdigit():
            print("use: python scripts/usage_cli.py set 25")
            return
        set_requests(path, today, int(arguments[1]))

    used = requests_this_month(path, today)
    limit = settings.monthly_request_limit
    print("month:", today.strftime("%Y-%m"))
    print("requests used:", used, "of", limit, "| left:", limit - used)


if __name__ == "__main__":
    main()
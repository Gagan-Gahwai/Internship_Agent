import argparse
import sys
from datetime import datetime

from internship_agent.config import get_settings
from internship_agent.excel_store import FileLockedError
from internship_agent.graph import build_graph
from internship_agent.logging_setup import setup_logging
from internship_agent.usage import BudgetExceededError


def main():
    setup_logging(get_settings().log_level)

    parser = argparse.ArgumentParser()
    parser.add_argument("designation", nargs="?", default="Data Science")
    parser.add_argument("--type", dest="job_type", choices=["internship", "job", "all"], default="internship")
    parser.add_argument("--days", type=int, default=None)
    parser.add_argument("--resume", default=None)
    args = parser.parse_args()

    days = args.days
    if days is None:
        if args.job_type == "internship":
            days = 30
        else:
            days = 7

    resume = args.resume is not None
    if resume:
        thread_id = args.resume
        payload = None
    else:
        thread_id = datetime.now().strftime("run-%Y%m%d-%H%M%S")
        payload = {"designation": args.designation, "job_type": args.job_type, "days": days}

    graph = build_graph()
    config = {"configurable": {"thread_id": thread_id}}
    print("thread_id:", thread_id)

    try:
        result = graph.invoke(payload, config)
    except FileLockedError as exc:
        print("\nERROR:", exc)
        print("Your search is saved in a checkpoint. Close Excel, then resume without searching again:")
        print('  python scripts/run_graph.py "' + args.designation + '" --resume ' + thread_id)
        sys.exit(1)
    except BudgetExceededError as exc:
        print("\nERROR:", exc)
        sys.exit(1)

    print("stats:", result.get("stats"))
    print("saved to:", result.get("output_path"))
    for row in result.get("rows", []):
        print("-", row["title"][:50], "|", row["company"][:30], "|", row["job_type"], "|", row["stipend"])

    print("\ncheckpoints (newest first):")
    for snapshot in graph.get_state_history(config):
        checkpoint_id = snapshot.config["configurable"]["checkpoint_id"]
        print(" ", checkpoint_id[:8], "| next node:", snapshot.next)


if __name__ == "__main__":
    main()
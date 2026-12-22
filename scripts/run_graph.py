import json
import sys
from datetime import datetime

from internship_agent.config import get_settings
from internship_agent.excel_store import FileLockedError
from internship_agent.graph import build_graph
from internship_agent.logging_setup import setup_logging
from internship_agent.usage import BudgetExceededError


def main() -> None:
    setup_logging(get_settings().log_level)
    designation = sys.argv[1] if len(sys.argv) > 1 else "Data Science"
    resume = len(sys.argv) > 2
    thread_id = sys.argv[2] if resume else datetime.now().strftime("run-%Y%m%d-%H%M%S")

    graph = build_graph()
    config = {"configurable": {"thread_id": thread_id}}
    print("thread_id:", thread_id)

    payload = None if resume else {"designation": designation}
    try:
        result = graph.invoke(payload, config)
    except FileLockedError as exc:
        print(f"\nERROR: {exc}")
        print("Your search is saved in a checkpoint. Close Excel, then resume without searching again:")
        print(f'  python scripts/run_graph.py "{designation}" {thread_id}')
        sys.exit(1)
    except BudgetExceededError as exc:
        print("\nERROR:", exc)
        sys.exit(1)

    print("stats:", result.get("stats"))
    print("saved to:", result.get("output_path"))
    for row in result.get("rows", []):
        print("-", row["title"][:50], "|", row["company"][:30], "|", row["work_mode"], "|", row["stipend"])

    print("\ncheckpoints (newest first):")
    for snapshot in graph.get_state_history(config):
        checkpoint_id = snapshot.config["configurable"]["checkpoint_id"]
        print(" ", checkpoint_id[:8], "| next node:", snapshot.next)


if __name__ == "__main__":
    main()
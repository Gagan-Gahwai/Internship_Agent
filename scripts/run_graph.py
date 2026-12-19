import json
import sys
from datetime import datetime

from internship_agent.config import get_settings
from internship_agent.graph import build_graph
from internship_agent.logging_setup import setup_logging


def main() -> None:
    setup_logging(get_settings().log_level)
    designation = sys.argv[1] if len(sys.argv) > 1 else "Data Science"
    resume = len(sys.argv) > 2
    thread_id = sys.argv[2] if resume else datetime.now().strftime("run-%Y%m%d-%H%M%S")

    graph = build_graph()
    config = {"configurable": {"thread_id": thread_id}}
    print("thread_id:", thread_id)

    payload = None if resume else {"designation": designation}
    result = graph.invoke(payload, config)

    print("stats:", result.get("stats"))

    for row in result.get("rows", []):
        print("-", row["title"][:50], "|", row["company"][:30], "|", row["work_mode"], "|", row["stipend"])
    

    print("\ncheckpoints (newest first):")
    for snapshot in graph.get_state_history(config):
        checkpoint_id = snapshot.config["configurable"]["checkpoint_id"]
        print(" ", checkpoint_id[:8], "| next node:", snapshot.next)


if __name__ == "__main__":
    main()
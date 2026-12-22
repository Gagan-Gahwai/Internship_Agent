import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from internship_agent.config import get_settings
from internship_agent.nodes.dedupe import dedupe_node
from internship_agent.nodes.enrich import enrich_node
from internship_agent.nodes.screen import screen_node
from internship_agent.nodes.search import search_node
from internship_agent.state import AgentState
from internship_agent.nodes.save import save_node
from internship_agent.nodes.personalize import personalize_node



def route_after_search(state: AgentState) -> str:
    return "enrich" if state.get("raw_jobs") else "end"


def build_graph():
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.data_dir / "checkpoints.sqlite", check_same_thread=False)
    checkpointer = SqliteSaver(conn)

    builder = StateGraph(AgentState)
    builder.add_node("search", search_node)
    builder.add_node("enrich", enrich_node)
    builder.add_node("screen", screen_node)
    builder.add_node("dedupe", dedupe_node)
    builder.add_node("personalize", personalize_node)
    builder.add_node("save", save_node)


    builder.add_edge(START, "search")
    builder.add_conditional_edges(
        "search", route_after_search, {"enrich": "enrich", "end": END}
    )
    builder.add_edge("enrich", "screen")
    builder.add_edge("screen", "dedupe")
    builder.add_edge("dedupe", "personalize")
    builder.add_edge("personalize", "save")
    builder.add_edge("save", END)
    return builder.compile(checkpointer=checkpointer)
from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes.search import search_node
from .nodes.classify import classify_node
from .nodes.rank import rank_node
from .nodes.compose import compose_node
from .nodes.repair import repair_node

def create_workflow():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("search", search_node)
    workflow.add_node("classify", classify_node)
    workflow.add_node("rank", rank_node)
    workflow.add_node("compose", compose_node)
    workflow.add_node("repair", repair_node)

    # Define edges
    workflow.set_entry_point("search")
    workflow.add_edge("search", "classify")
    workflow.add_edge("classify", "rank")
    workflow.add_edge("rank", "compose")

    # Conditional edge for repair
    def should_repair(state: AgentState):
        if state.get("error") == "JSON validation failed" and state.get("retry_count", 0) < 3:
            return "repair"
        return END

    workflow.add_conditional_edges(
        "compose",
        should_repair,
        {
            "repair": "repair",
            END: END
        }
    )
    
    workflow.add_edge("repair", END)

    return workflow.compile()

from ..state import AgentState

def rank_node(state: AgentState):
    """
    Deduplicate and rank INCLUDED items.
    """
    print("---RANKING & DEDUPLICATING---")
    included = [a for a in state["classified_articles"] if a["decision"] == "INCLUDE"]
    
    # Simple deduplication by title (case insensitive)
    seen_titles = set()
    unique_included = []
    for item in included:
        title_lower = item["title"].lower()
        if title_lower not in seen_titles:
            seen_titles.add(title_lower)
            unique_included.append(item)
    
    # In a real app, we would use state["user_preferences"] to rank here.
    # For now, we'll just keep them as is.
    
    return {"included_items": unique_included}

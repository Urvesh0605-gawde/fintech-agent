from ..state import AgentState
from ..scripts.tools import search_fintech_news

def search_node(state: AgentState):
    """
    Search for candidate articles.
    """
    print("---SEARCHING---")
    query = "fintech news banks asset management"
    articles = search_fintech_news(query)
    
    return {
        "raw_articles": articles,
        "retry_count": 0
    }

from typing import List, Optional, TypedDict, Annotated
import operator

class NewsItem(TypedDict):
    title: str
    snippet: str
    publication: str
    url: str
    published_time: str

class ClassifiedItem(NewsItem):
    decision: str
    exclusion_reason: Optional[str]
    entities: List[str]
    topic_type: str
    impact_summary: str
    confidence: float

class AgentState(TypedDict):
    # Input
    digest_date: str
    time_window_hours: int
    
    # Internal state
    raw_articles: List[NewsItem]
    classified_articles: Annotated[List[ClassifiedItem], operator.add]
    included_items: List[ClassifiedItem]
    
    # Output
    final_json: Optional[dict]
    email_body: Optional[str]
    
    # Control
    retry_count: int
    error: Optional[str]

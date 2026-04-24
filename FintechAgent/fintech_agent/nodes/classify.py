import json
from ..state import AgentState, ClassifiedItem
from ..scripts.utils import call_llm, read_prompt

def classify_node(state: AgentState):
    """
    Classify candidate articles using Gemini.
    """
    print("---CLASSIFYING---")
    system_prompt = read_prompt("system")
    classifier_prompt_template = read_prompt("classifier")
    
    classified_articles = []
    
    for article in state["raw_articles"]:
        prompt = classifier_prompt_template.format(
            title=article["title"],
            snippet=article["snippet"],
            publication=article["publication"],
            url=article["url"],
            published_time=article["published_time"]
        )
        
        try:
            text = call_llm(f"{system_prompt}\n\n{prompt}", temperature=0.1)
            # Clean up potential markdown formatting in response
            text = text.replace("```json", "").replace("```", "").strip()
            decision_data = json.loads(text)
            
            # Merge with article info
            classified_item = {**article, **decision_data}
            classified_articles.append(classified_item)
        except Exception as e:
            print(f"Error classifying article: {e}")
            # Fallback to exclude on error
            classified_articles.append({
                **article,
                "decision": "EXCLUDE",
                "exclusion_reason": f"Parsing Error: {str(e)}",
                "entities": [],
                "topic_type": "Error",
                "impact_summary": "",
                "confidence": 0.0
            })
            
    return {"classified_articles": classified_articles}

import json
from ..state import AgentState
from ..scripts.utils import call_llm, read_prompt

def compose_node(state: AgentState):
    """
    Generate the final digest (JSON + Email).
    """
    print("---COMPOSING DIGEST---")
    composer_prompt_template = read_prompt("composer")
    
    included_items_str = json.dumps(state["included_items"], indent=2)
    counts = {
        "total_processed": len(state["classified_articles"]),
        "included": len(state["included_items"])
    }
    
    prompt = composer_prompt_template.format(
        digest_date=state["digest_date"],
        time_window_hours=state["time_window_hours"],
        included_items=included_items_str,
        counts=json.dumps(counts)
    )
    
    try:
        output = call_llm(prompt, temperature=0.2)
        
        # Split into JSON and Email Body
        parts = output.split("B) EMAIL BODY")
        json_part = parts[0].replace("A) STRICT JSON:", "").replace("A) STRICT JSON", "").strip()
        json_part = json_part.replace("```json", "").replace("```", "").strip()
        
        final_json = json.loads(json_part)
        email_body = parts[1].strip() if len(parts) > 1 else "Email body missing."
        # Remove the "(Gmail-ready plain text)" header line
        email_body = email_body.replace("(Gmail-ready plain text)", "").strip()
        email_body = email_body.lstrip(":").strip()
        
        return {
            "final_json": final_json,
            "email_body": email_body,
            "retry_count": state["retry_count"] + 1
        }
    except Exception as e:
        print(f"Error parsing composer output: {e}")
        return {
            "error": "JSON validation failed",
            "retry_count": state["retry_count"] + 1
        }

import json
from ..state import AgentState
from ..scripts.utils import call_llm, read_prompt

def repair_node(state: AgentState):
    """
    Repair invalid JSON output.
    """
    print("---REPAIRING JSON---")
    repair_prompt_template = read_prompt("repair")
    
    expected_format = """
    {
      "digest_date": "YYYY-MM-DD",
      "time_window_hours": 24,
      "included_items": [...]
    }
    """
    
    prompt = repair_prompt_template.format(
        invalid_output="The previous composer output was malformed.",
        expected_format=expected_format
    )
    
    try:
        text = call_llm(prompt, temperature=0.1)
        text = text.replace("```json", "").replace("```", "").strip()
        final_json = json.loads(text)
        return {
            "final_json": final_json,
            "error": None
        }
    except:
        return {"error": "Repair failed"}

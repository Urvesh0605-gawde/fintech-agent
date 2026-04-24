import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Models to try in order — each has its own separate quota
FALLBACK_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-pro-latest",
    "gemini-3-flash-preview",
]

_client = None

def get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment or .env file")
        _client = genai.Client(api_key=api_key)
    return _client


def call_llm(prompt: str, temperature: float = 0.1, max_retries: int = 3) -> str:
    """
    Call Gemini with automatic model fallback and retry on quota errors.
    Returns the text response.
    """
    client = get_client()

    for model_name in FALLBACK_MODELS:
        for attempt in range(max_retries):
            try:
                print(f"  -> Trying {model_name} (attempt {attempt + 1})...")
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                    ),
                )
                return response.text
            except Exception as e:
                err_str = str(e)
                if "429" in err_str or "ResourceExhausted" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                    if "PerDay" in err_str or "Daily" in err_str.lower():
                        print(f"  [X] Daily quota exhausted for {model_name}, trying next model...")
                        break  # skip to next model
                    else:
                        wait = (2 ** attempt) * 5
                        print(f"  [WAIT] Rate limited, waiting {wait}s before retry...")
                        time.sleep(wait)
                else:
                    raise  # re-raise non-quota errors

    raise RuntimeError("All models exhausted quota. Please wait or use a new API key.")


def read_prompt(name: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "prompts", f"{name}.txt")
    with open(path, "r") as f:
        return f.read()

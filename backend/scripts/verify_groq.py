
import sys
import os
# Add the project root to sys.path to allow imports from backend.app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.app.config import config
from openai import OpenAI

def test_groq():
    print("Testing Groq API Connection...")
    print(f"API Key present: {'Yes' if config.GROQ_API_KEY else 'No'}")
    print(f"Model: {config.LLM_MODEL}")
    
    if not config.GROQ_API_KEY:
        print("ERROR: GROQ_API_KEY is missing in configuration.")
        return

    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=config.GROQ_API_KEY
    )

    try:
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "user", "content": "Say 'Groq is working' if you can read this."}
            ]
        )
        print("Success! Response:")
        print(response.choices[0].message.content)
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    test_groq()


import requests
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from backend.app.config import config

def verify_raw_gpt2():
    print("Verifying Raw requests to GPT2...")
    # Trying the standard inference URL
    API_URL = "https://router.huggingface.co/models/gpt2"
    headers = {"Authorization": f"Bearer {config.HUGGINGFACE_API_KEY}"}
    
    payload = {"inputs": "Hello world"}
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    verify_raw_gpt2()

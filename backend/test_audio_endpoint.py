import requests
import sys

def test_audio():
    url = "http://localhost:8000/audio-overview"
    payload = {"script": "This is a test audio generation."}
    
    try:
        print(f"Sending request to {url}...")
        res = requests.post(url, json=payload)
        print(f"Status Code: {res.status_code}")
        if res.status_code == 200:
            print("Response:", res.json())
        else:
            print("Error Response:", res.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_audio()

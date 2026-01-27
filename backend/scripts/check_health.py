
import requests
import sys

def check_health():
    url = "http://127.0.0.1:8000/"
    try:
        response = requests.get(url, timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        if response.status_code == 200:
            print("HEALTHY")
        else:
            print("UNHEALTHY")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    check_health()

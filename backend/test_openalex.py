import requests
import time

def test_openalex():
    base_url = "https://api.openalex.org/works"
    params = {
        "search": "Deep Learning",
        "sort": "cited_by_count:desc",
        "per_page": 1,
        "select": "id,title,cited_by_count"
    }
    print("Sending request to OpenAlex...")
    start = time.time()
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"Time: {time.time() - start:.2f}s")
        print(f"Status: {response.status_code}")
        print(f"Data: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_openalex()

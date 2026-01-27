import requests
import json

def test_slides():
    url = "http://localhost:8000/generate-slide-deck"
    # Using a fake notebook_id or one that exists if I knew it.
    # The error might happen before fetching if imports fail.
    # But fetching needs a notebook ID. 
    # I'll create a notebook first to be clean.
    
    # 1. Create Notebook
    create_res = requests.post("http://localhost:8000/notebooks", json={"name": "Slide Test", "description": "Test"})
    if create_res.status_code != 200:
        print("Failed to create notebook:", create_res.text)
        return
    notebook_id = create_res.json()["id"]
    print(f"Created Notebook: {notebook_id}")
    
    # 2. Add some dummy content (Import) 
    # Slides need context.
    import_res = requests.post(
        "http://localhost:8000/import_paper", 
        json={
            "notebook_id": notebook_id, 
            "url": "http://example.com", 
            "title": "Test Paper", 
            "source": "Test"
        }
    )
    print("Import Status:", import_res.status_code)
    
    # 3. Generate Slides
    print("Generating slides...")
    res = requests.post(url, json={"notebook_id": notebook_id})
    print(f"Status Code: {res.status_code}")
    if res.status_code != 200:
        print("Error Response:", res.text)
    else:
        print("Success:", res.json().get("download_url"))

if __name__ == "__main__":
    test_slides()

import requests
import uuid
import time

BASE_URL = "http://localhost:8000"

def create_notebook(name):
    res = requests.post(f"{BASE_URL}/notebooks", json={"name": name, "description": "Test notebook"})
    res.raise_for_status()
    return res.json()["id"]

def import_fake_paper(notebook_id, title, content):
    # Depending on how the backend handles imports, we might need to bypass the /import_paper endpoint 
    # if it requires external fetching.
    # Looking at main.py lines 114-143, it writes content directly if we look at the implementation I read earlier.
    # Wait, the read impl of import_paper (lines 114+) takes a URL and *simulates* fetching by writing a file 
    # based on the request.title (line 121: content = ...).
    # But wait, looking at line 121 in main.py:
    # content = f"Title: {request.title}\nSource: {request.source}\nLink: {request.url}\n\nAbstract/Summary:\n(Content fetched from API would go here, or we scrape the URL if possible)"
    # This means I can't inject arbitrary content easily through the API to test retrieval of *that* content 
    # unless I rely on the Title being searchable.
    
    # Let's use the title as the unique controllable factor.
    
    res = requests.post(f"{BASE_URL}/import_paper", json={
        "notebook_id": notebook_id,
        "url": "http://example.com",
        "title": title,
        "source": "OpenAlex"
    })
    res.raise_for_status()
    print(f"Imported '{title}' into {notebook_id}")
    time.sleep(1) # Allow indexing if async (it's sync in main.py but good practice)

def query_notebook(notebook_id, query):
    res = requests.post(f"{BASE_URL}/query", json={
        "notebook_id": notebook_id,
        "query": query,
        "k": 5
    })
    res.raise_for_status()
    return res.json()

def test_isolation():
    print("Creating Notebook A...")
    nb_a = create_notebook("Notebook A")
    
    print("Creating Notebook B...")
    nb_b = create_notebook("Notebook B")
    
    unique_term_a = f"Project_Alpha_{uuid.uuid4().hex[:6]}"
    unique_term_b = f"Project_Beta_{uuid.uuid4().hex[:6]}"
    
    print(f"Importing Unique Paper A ({unique_term_a}) into Notebook A...")
    import_fake_paper(nb_a, unique_term_a, "Content for A")
    
    print(f"Importing Unique Paper B ({unique_term_b}) into Notebook B...")
    import_fake_paper(nb_b, unique_term_b, "Content for B")
    
    # Query A for B
    print(f"\nQuerying Notebook A for term '{unique_term_b}' (Expect NO match)...")
    res_a_b = query_notebook(nb_a, unique_term_b)
    citations_a_b = res_a_b.get("citations", [])
    matches_a_b = [c for c in citations_a_b if unique_term_b in c['text_snippet'] or unique_term_b in c['paper_id']]
    
    if not matches_a_b:
        print("PASS: Notebook A did not find Notebook B's unique term.")
    else:
        print(f"FAIL: Notebook A Found: {matches_a_b}")

    # Query B for A
    print(f"\nQuerying Notebook B for term '{unique_term_a}' (Expect NO match)...")
    res_b_a = query_notebook(nb_b, unique_term_a)
    citations_b_a = res_b_a.get("citations", [])
    matches_b_a = [c for c in citations_b_a if unique_term_a in c['text_snippet'] or unique_term_a in c['paper_id']]
    
    if not matches_b_a:
        print("PASS: Notebook B did not find Notebook A's unique term.")
    else:
        print(f"FAIL: Notebook B Found: {matches_b_a}")

    # Query A for A
    print(f"\nQuerying Notebook A for term '{unique_term_a}' (Expect MATCH)...")
    res_a_a = query_notebook(nb_a, unique_term_a)
    citations_a_a = res_a_a.get("citations", [])
    # Matches might be in title or paper_id (which is in metadata)
    # The snippet might contain the title if it's the start of the file
    matches_a_a = [c for c in citations_a_a if unique_term_a in c['text_snippet'] or unique_term_a in c.get('paper_id', '')]
    
    # Note: Search is embedding based, so exact string match in snippet isn't guaranteed if chunks are weird, 
    # but since our unique term IS the title, it should be very semantically close to itself 
    # AND likely appear in the text literal if index includes title.
    # main.py line 121: content starts with "Title: {title}"
    
    if matches_a_a or any(unique_term_a in str(c) for c in citations_a_a):
         print("PASS: Notebook A found its own unique term.")
    else:
         print(f"WARNING: Notebook A might not have found its own term. Citations: {citations_a_a}")
         
    print("\nTest completed.")

if __name__ == "__main__":
    test_isolation()

from backend.app.db import db
import time

print("--- Testing Database ---")
try:
    notebooks = db.list_notebooks()
    print(f"Current Notebooks: {len(notebooks)}")
    for nb in notebooks:
        print(f" - {nb['id']}: {nb['name']}")

    print("\n--- Creating Test Notebook ---")
    new_id = "test_nb_" + str(int(time.time()))
    db.create_notebook(new_id, "Test Notebook", "Diagnostic Test")
    print(f"Created notebook with ID: {new_id}")

    notebooks_after = db.list_notebooks()
    print(f"Notebooks after creation: {len(notebooks_after)}")
    
    found = False
    for nb in notebooks_after:
        if nb['id'] == new_id:
            found = True
            print(f"Success: Found created notebook {nb['name']}")
    
    if not found:
        print("Error: Created notebook not found in list!")
        
except Exception as e:
    print(f"Database Error: {e}")

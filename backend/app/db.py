import sqlite3
import json
import time
from typing import List, Dict, Optional
import os

DB_PATH = "notebooks.db"

class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._get_conn()
        c = conn.cursor()
        
        # Notebooks Table
        c.execute('''CREATE TABLE IF NOT EXISTS notebooks (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            created_at REAL
        )''')

        # Documents Table
        c.execute('''CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            notebook_id TEXT,
            filename TEXT,
            upload_path TEXT,
            uploaded_at REAL,
            FOREIGN KEY (notebook_id) REFERENCES notebooks (id)
        )''')

        # Chat Messages Table
        c.execute('''CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            notebook_id TEXT,
            role TEXT,
            content TEXT,
            citations TEXT, -- JSON string
            timestamp REAL,
            FOREIGN KEY (notebook_id) REFERENCES notebooks (id)
        )''')
        
        conn.commit()
        conn.close()

    def create_notebook(self, notebook_id: str, name: str, description: str = "", created_at: float = None):
        if created_at is None:
            created_at = time.time()
        conn = self._get_conn()
        try:
            c = conn.cursor()
            c.execute("INSERT INTO notebooks (id, name, description, created_at) VALUES (?, ?, ?, ?)",
                      (notebook_id, name, description, created_at))
            conn.commit()
        finally:
            conn.close()
        return notebook_id

    def delete_notebook(self, notebook_id: str):
        conn = self._get_conn()
        try:
            c = conn.cursor()
            # Delete related data first
            c.execute("DELETE FROM messages WHERE notebook_id = ?", (notebook_id,))
            c.execute("DELETE FROM documents WHERE notebook_id = ?", (notebook_id,))
            # Delete the notebook
            c.execute("DELETE FROM notebooks WHERE id = ?", (notebook_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting notebook: {e}")
            return False
        finally:
            conn.close()

    def list_notebooks(self) -> List[Dict]:
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        try:
            c = conn.cursor()
            c.execute("SELECT * FROM notebooks ORDER BY created_at DESC")
            rows = c.fetchall()
            notebooks = [dict(row) for row in rows]
            return notebooks
        finally:
            conn.close()

    def get_notebook(self, notebook_id: str) -> Optional[Dict]:
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        try:
            c = conn.cursor()
            c.execute("SELECT * FROM notebooks WHERE id = ?", (notebook_id,))
            row = c.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def add_document(self, doc_id: str, notebook_id: str, filename: str, upload_path: str):
        conn = self._get_conn()
        try:
            c = conn.cursor()
            c.execute("INSERT INTO documents (id, notebook_id, filename, upload_path, uploaded_at) VALUES (?, ?, ?, ?, ?)",
                      (doc_id, notebook_id, filename, upload_path, time.time()))
            conn.commit()
        finally:
            conn.close()

    def get_documents(self, notebook_id: str) -> List[Dict]:
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        try:
            c = conn.cursor()
            c.execute("SELECT * FROM documents WHERE notebook_id = ?", (notebook_id,))
            rows = c.fetchall()
            docs = [dict(row) for row in rows]
            return docs
        finally:
            conn.close()

    def add_message(self, notebook_id: str, role: str, content: str, citations: List[Dict] = []):
        conn = self._get_conn()
        try:
            c = conn.cursor()
            c.execute("INSERT INTO messages (notebook_id, role, content, citations, timestamp) VALUES (?, ?, ?, ?, ?)",
                      (notebook_id, role, content, json.dumps(citations), time.time()))
            conn.commit()
        finally:
            conn.close()

    def get_messages(self, notebook_id: str) -> List[Dict]:
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        try:
            c = conn.cursor()
            c.execute("SELECT * FROM messages WHERE notebook_id = ? ORDER BY id ASC", (notebook_id,))
            rows = c.fetchall()
            messages = []
            for row in rows:
                d = dict(row)
                d['citations'] = json.loads(d['citations']) if d['citations'] else []
                messages.append(d)
            return messages
        finally:
            conn.close()

db = Database()

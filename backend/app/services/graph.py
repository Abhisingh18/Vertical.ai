import sqlite3
import json

DB_PATH = "notebooks.db"

class GraphService:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()
        
    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._get_conn()
        c = conn.cursor()
        # Knowledge Graph Nodes
        c.execute('''CREATE TABLE IF NOT EXISTS graph_nodes (
            id TEXT PRIMARY KEY,
            notebook_id TEXT,
            label TEXT,
            type TEXT, -- Concept, Paper, Author
            data TEXT -- JSON blob for extra info
        )''')
        # Knowledge Graph Edges
        c.execute('''CREATE TABLE IF NOT EXISTS graph_edges (
            source TEXT,
            target TEXT,
            relation TEXT,
            notebook_id TEXT,
            PRIMARY KEY (source, target, relation)
        )''')
        conn.commit()
        conn.close()

    def add_node(self, notebook_id, node_id, label, type="Concept", data={}):
        conn = self._get_conn()
        c = conn.cursor()
        try:
            c.execute("INSERT OR IGNORE INTO graph_nodes VALUES (?, ?, ?, ?, ?)", 
                      (node_id, notebook_id, label, type, json.dumps(data)))
            conn.commit()
        finally:
            conn.close()

    def add_edge(self, notebook_id, source, target, relation):
        conn = self._get_conn()
        c = conn.cursor()
        try:
            c.execute("INSERT OR IGNORE INTO graph_edges VALUES (?, ?, ?, ?)", 
                      (source, target, relation, notebook_id))
            conn.commit()
        finally:
            conn.close()

    def add_paper(self, paper_id: str, title: str, chunks: list):
        """
        Add a paper node to the graph.
        """
        # For now, just a placeholder or minimal node creation
        # We don't have notebook_id easily here in the signature called by main.py
        # Check main.py usage: graph_store.add_paper(data["paper_id"], data["title"], chunks)
        # It misses notebook_id. We might need to update main.py call or store it generically.
        # But GraphService DB schema requires notebook_id.
        pass


    def get_notebook_graph(self, notebook_id):
        conn = self._get_conn()
        c = conn.cursor()
        
        nodes = []
        edges = []
        
        try:
            c.execute("SELECT id, label, type, data FROM graph_nodes WHERE notebook_id=?", (notebook_id,))
            for row in c.fetchall():
                nodes.append({
                    "id": row[0],
                    "label": row[1],
                    "type": row[2],
                    "data": json.loads(row[3])
                })
                
            c.execute("SELECT source, target, relation FROM graph_edges WHERE notebook_id=?", (notebook_id,))
            for row in c.fetchall():
                edges.append({
                    "source": row[0],
                    "target": row[1],
                    "label": row[2]
                })
        finally:
            conn.close()
            
        return {"nodes": nodes, "edges": edges}

    def expand_node(self, notebook_id, node_id):
        """
        Simulate AI expansion for now. In full version, this would query RAG 
        to find related concepts.
        """
        # Mock expansion for MVP
        new_nodes = [
            {"id": f"{node_id}_1", "label": f"Sub-concept A of {node_id}", "type": "SubConcept"},
            {"id": f"{node_id}_2", "label": f"Sub-concept B of {node_id}", "type": "SubConcept"}
        ]
        
        for n in new_nodes:
            self.add_node(notebook_id, n["id"], n["label"], n["type"])
            self.add_edge(notebook_id, node_id, n["id"], "HAS_PART")
            
        return self.get_notebook_graph(notebook_id)

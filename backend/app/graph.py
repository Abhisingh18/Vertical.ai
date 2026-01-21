from neo4j import GraphDatabase
from .config import config

class GraphStore:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            config.NEO4J_URI, 
            auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
        )

    def close(self):
        self.driver.close()

    def add_paper(self, paper_id: str, title: str, chunks: list):
        with self.driver.session() as session:
            session.execute_write(self._create_paper_node, paper_id, title)
            # Link chunks/concepts? For now, we link paper to generic "Research" node or similar
            # In a real system, we'd extract entities and link them.
            
    @staticmethod
    def _create_paper_node(tx, paper_id, title):
        query = (
            "MERGE (p:Paper {id: $paper_id}) "
            "SET p.title = $title "
            "RETURN p"
        )
        tx.run(query, paper_id=paper_id, title=title)

    def get_context(self, paper_ids: list):
        # Fetch related nodes for these papers
        # Placeholder for complex graph traversal
        return []

graph_store = GraphStore()

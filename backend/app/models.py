from pydantic import BaseModel
from typing import List, Optional, Dict

class IngestResponse(BaseModel):
    paper_id: str
    message: str
    chunks_count: int
    nodes_created: int

class Notebook(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    created_at: float

class CreateNotebookRequest(BaseModel):
    name: str
    description: Optional[str] = ""

class ChatMessage(BaseModel):
    role: str
    content: str
    citations: List['Citation'] = []
    timestamp: Optional[float] = None

class QueryRequest(BaseModel):
    notebook_id: str
    query: str
    k: int = 5

class Citation(BaseModel):
    paper_id: str
    text_snippet: str
    score: float

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    graph_context: List[str]

class GenerateRequest(BaseModel):
    notebook_id: str
    type: str # audio, mind_map, quiz, etc.
    context_filter: List[str] = [] # Optional: specific paper IDs
    graph_context: List[str]

class ExpandNodeRequest(BaseModel):
    notebook_id: str
    node_label: str
    context_filter: List[str] = []

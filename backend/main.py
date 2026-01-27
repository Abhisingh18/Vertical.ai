from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
import uuid
import time
from .app.config import config
from .app.ingest import ingest_pipeline
from .app.vector import vector_store
from .app.reasoning import reasoning_engine
from .app.db import db
from .app.services import search as search_service
from .app.services import rag as rag_service
from .app.services.graph import GraphService as KnowledgeGraphService # Alias
from .app.models import (
    QueryRequest, QueryResponse, IngestResponse, GenerateRequest, ExpandNodeRequest,
    CreateNotebookRequest, Notebook, ChatMessage
)
from .app.routers import audio, slides, quiz, flashcards, infographics, tables, reports
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional

# Initialize Services
graph_store = KnowledgeGraphService()

class SearchRequest(BaseModel):
    query: str
    mode: str = "academic" # academic, web
    limit: int = 5

class SearchResult(BaseModel):
    id: str
    title: str
    abstract: str
    authors: List[str]
    year: Optional[int]
    citations: Optional[int]
    venue: Optional[str]
    source: str
    url: str

class ImportRequest(BaseModel):
    notebook_id: str
    url: str
    title: str
    source: str

app = FastAPI(title="AI Research Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(audio.router)
app.include_router(slides.router)
app.include_router(quiz.router)
app.include_router(flashcards.router)
app.include_router(infographics.router)
app.include_router(tables.router)
app.include_router(reports.router)

# --- Notebook Management ---

@app.post("/notebooks", response_model=Notebook)
async def create_notebook(request: CreateNotebookRequest):
    notebook_id = str(uuid.uuid4())
    created_at = time.time()
    db.create_notebook(notebook_id, request.name, request.description, created_at)
    return {
        "id": notebook_id,
        "name": request.name,
        "description": request.description,
        "created_at": created_at
    }

@app.get("/notebooks")
async def list_notebooks():
    return db.list_notebooks()

@app.get("/notebooks/{notebook_id}")
async def get_notebook(notebook_id: str):
    notebook = db.get_notebook(notebook_id)
    if not notebook:
        raise HTTPException(status_code=404, detail="Notebook not found")
    return notebook

@app.delete("/notebooks/{notebook_id}")
async def delete_notebook(notebook_id: str):
    success = db.delete_notebook(notebook_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete notebook")
    # Also clean up the upload directory
    notebook_dir = os.path.join(config.UPLOAD_DIR, notebook_id)
    if os.path.exists(notebook_dir):
        try:
            shutil.rmtree(notebook_dir)
        except Exception as e:
            print(f"Failed to delete directory {notebook_dir}: {e}")
    return {"status": "success", "message": "Notebook deleted"}

@app.get("/notebooks/{notebook_id}/chat")
async def get_notebook_chat(notebook_id: str):
    return db.get_messages(notebook_id)

@app.get("/notebooks/{notebook_id}/documents")
async def get_notebook_documents(notebook_id: str):
    return db.get_documents(notebook_id)

# --- Search & Import ---

@app.post("/search", response_model=List[SearchResult])
async def search_endpoint(request: SearchRequest):
    if request.mode == "web":
        return search_service.search_tavily(request.query, request.limit)
    else:
        return search_service.search_openalex(request.query, request.limit)

@app.post("/import_paper")
async def import_paper(request: ImportRequest):
    # 1. Download/Fetch content
    # For OpenAlex, we might need a PDF URL. For Tavily, we have the page content ideally.
    # This is a complex step. For MVP, if it's OpenAlex, we try to find an Open Access URL.
    # If not found, we might just ingest the abstract as a "paper".
    
    # Simulating import by creating a text file with available info
    content = f"Title: {request.title}\nSource: {request.source}\nLink: {request.url}\n\nAbstract/Summary:\n(Content fetched from API would go here, or we scrape the URL if possible)"
    
    filename = f"{request.title[:50].replace(' ', '_')}.txt"
    nb_dir = os.path.join(config.UPLOAD_DIR, request.notebook_id)
    os.makedirs(nb_dir, exist_ok=True)
    file_path = os.path.join(nb_dir, filename)
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    # Trigger Ingestion (Simplified version of /ingest logic)
    # Ideally we refactor /ingest to be a function call, not just an endpoint
    
    # 2. Add to DB
    doc_id = str(uuid.uuid4())
    db.add_document(doc_id, request.notebook_id, filename, file_path)
    
    # 3. Vector Embed
    chunks = ingest_pipeline.chunk_text(content)
    metadatas = [{"paper_id": doc_id, "chunk_index": i, "notebook_id": request.notebook_id} for i in range(len(chunks))]
    vector_store.add_chunks(chunks, metadatas)
    
    return {"status": "success", "doc_id": doc_id, "message": f"Imported {request.title}"}

# --- Ingestion ---

@app.post("/ingest", response_model=IngestResponse)
async def ingest_pdf(
    file: UploadFile = File(...),
    notebook_id: str = Form(...) 
):
    # Ensure notebook specific directory
    nb_dir = os.path.join(config.UPLOAD_DIR, notebook_id)
    os.makedirs(nb_dir, exist_ok=True)
    
    file_path = os.path.join(nb_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 1. Pipeline
    data = ingest_pipeline.extract_text_from_pdf(file_path)
    chunks = ingest_pipeline.chunk_text(data["full_text"])
    
    # 2. Database Record
    doc_id = str(uuid.uuid4())
    db.add_document(doc_id, notebook_id, file.filename, file_path)
    
    # 3. Vector Store (Namespace by notebook_id ideally, or filter metadata)
    # Adding notebook_id to metadata allows filtering later
    metadatas = [{"paper_id": data["paper_id"], "chunk_index": i, "notebook_id": notebook_id} for i in range(len(chunks))]
    vector_store.add_chunks(chunks, metadatas)
    
    # 4. Graph Store
    graph_store.add_paper(notebook_id, data["paper_id"], data["title"], chunks)
    
    return IngestResponse(
        paper_id=data["paper_id"],
        message="Ingestion successful",
        chunks_count=len(chunks),
        nodes_created=1 
    )

# --- Query & Reasoning ---

@app.post("/query", response_model=QueryResponse)
async def query_system(request: QueryRequest):
    # Record User Message
    db.add_message(request.notebook_id, "user", request.query)

    # 1. Retrieval
    results = vector_store.search(request.query, k=request.k, notebook_id=request.notebook_id)
    context_chunks = [{"text": r[0], "doc_id": r[1].get("paper_id", "unknown")} for r in results]
    
    # 2. Reasoning (Hugging Face)
    # Pass notebook context if needed, for now using vector results
    answer = rag_service.generate_answer(request.query, context_chunks)
    
    # 3. Citations
    citations = []
    for i, (text, meta, score) in enumerate(results):
        citations.append({
            "paper_id": meta.get("paper_id", "Unknown"),
            "text_snippet": text[:100] + "...",
            "score": score
        })
    
    # Record Assistant Message
    # We must convert Pydantic models to dicts or keep as lists for JSON serialization in DB
    citations_dict = [c for c in citations] 
    db.add_message(request.notebook_id, "assistant", answer, citations_dict)
        
    return QueryResponse(
        answer=answer,
        citations=citations,
        graph_context=[]
    )

@app.post("/generate", response_model=QueryResponse)
async def generate_content_endpoint(request: GenerateRequest):
    # Similar persistence can be added if we want to save "generated" actions in chat
    context_chunks = vector_store.search("summary main points conclusion", k=10, notebook_id=request.notebook_id)
    
    if request.type == 'mind_map':
        answer = reasoning_engine.generate_mind_map_root(context_chunks)
    else:
        answer = reasoning_engine.generate_content(request.type, context_chunks)
        # Auto-save generated content to chat? 
        # Requirement says "Every question and AI answer is saved". 
        # Tools might be separate, but let's save them for history completeness.
        db.add_message(request.notebook_id, "assistant", f"**Generated {request.type}:**\n{answer}")
    
    return QueryResponse(
        answer=answer,
        citations=[],
        graph_context=[]
    )

@app.post("/expand_node_mind_map")
async def expand_node_endpoint(request: ExpandNodeRequest):
    # Use Graph Service for expansion
    # We cheat a bit for MVP: we use the graph service to 'simulate' expansion
    # In a real app we'd query LLM to get new nodes, then add to graph
    
    # For now, let's just return the graph neighbors if they exist, or generate new ones
    # graph_data = graph_store.expand_node(request.notebook_id, request.node_label)
    
    # Reverting to LLM generation for visual effect if graph is empty, 
    # but strictly we should use graph_store.
    
    context_chunks = vector_store.search(f"{request.node_label} details", k=5, notebook_id=request.notebook_id)
    # Using the original simple reasoning engine for quick string generation for now
    # ideally rag_service should handle structure generation too
    answer = reasoning_engine.generate_mind_map_children(request.node_label, [r[0] for r in context_chunks])
    
    return QueryResponse(
        answer=answer,
        citations=[],
        graph_context=[]
    )

@app.get("/")
def read_root():
    return {"status": "AI Research Assistant Backend is Running"}

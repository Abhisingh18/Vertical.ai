# Vertical.ai (Thinking Notebook)

## Overview
This is a sophisticated AI Research Assistant capable of ingesting PDF research papers, parsing them into a Knowledge Graph and Vector Store, and answering questions with strict citations.

## Architecture
- **Backend**: FastAPI
- **Frontend**: React + Tailwind CSS
- **Storage**: Neo4j (Graph), FAISS (Vector)
- **AI**: OpenAI / Groq + SentenceTransformer

## Setup

1. **Prerequisites**
   - Python 3.9+
   - Node.js 16+
   - Docker (for Neo4j)

2. **Environment**
   - Copy `.env.example` to `.env` and fill API keys.
   - Run Neo4j: `docker-compose up -d` (or run local Neo4j desktop).

3. **Backend**
   ```bash
   pip install -r backend/requirements.txt
   uvicorn backend.main:app --reload
   ```

4. **Frontend**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Features
- **PDF Ingestion**: Layout-aware parsing.
- **RAG**: Semantic search using SciBERT/MiniLM.
- **Knowledge Graph**: Structured nodes for cross-paper reasoning.
- **Citations**: Answers linked to specific text chunks.

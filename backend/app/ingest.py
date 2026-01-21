import fitz  # PyMuPDF
from typing import List, Dict
import os
from .config import config

class IngestionPipeline:
    def __init__(self):
        pass

    def extract_text_from_pdf(self, file_path: str) -> Dict:
        """
        Extracts text and metadata from PDF.
        Returns a dict with title, paper_id, and sections.
        """
        doc = fitz.open(file_path)
        full_text = ""
        
        # Basic metadata extract
        metadata = doc.metadata
        title = metadata.get('title') if metadata.get('title') else os.path.basename(file_path)
        
        sections = {"abstract": "", "body": []}
        
        for page in doc:
            text = page.get_text()
            full_text += text
            # Todo: improved section parsing based on headers
            
        return {
            "title": title,
            "paper_id": os.path.basename(file_path), # Simple ID
            "full_text": full_text,
            "page_count": len(doc)
        }

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Simple overlapping chunker. 
        In production, use tiktoken to count tokens.
        Here we approximate 1 word ~ 1.3 tokens or just split by characters/words.
        """
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
        return chunks

ingest_pipeline = IngestionPipeline()

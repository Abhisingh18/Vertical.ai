from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..services.flashcard_service import flashcard_service

router = APIRouter()

class FlashcardGenerationRequest(BaseModel):
    notebook_id: str
    difficulty: str = "medium"
    num_cards: int = 5

@router.post("/generate-flashcards")
def generate_flashcards(payload: FlashcardGenerationRequest):
    try:
        result = flashcard_service.generate_flashcards(payload.notebook_id, payload.num_cards, payload.difficulty)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

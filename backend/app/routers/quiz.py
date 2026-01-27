from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..services.quiz_service import quiz_service

router = APIRouter()

class QuizGenerationRequest(BaseModel):
    notebook_id: str
    difficulty: str = "medium"
    num_questions: int = 5

@router.post("/generate-quiz")
def generate_quiz(payload: QuizGenerationRequest):
    try:
        result = quiz_service.generate_quiz(payload.notebook_id, payload.num_questions, payload.difficulty)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

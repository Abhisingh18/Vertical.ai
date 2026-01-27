from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.slides_service import slides_service

router = APIRouter()

class SlideGenerationRequest(BaseModel):
    notebook_id: str
    style: str = "research"

@router.post("/generate-slide-deck")
def generate_slides(payload: SlideGenerationRequest):
    try:
        result = slides_service.generate_slide_deck(payload.notebook_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.infographic_service import infographic_service

router = APIRouter()

class InfographicRequest(BaseModel):
    notebook_id: str

@router.post("/generate-infographic")
def generate_infographic(payload: InfographicRequest):
    try:
        result = infographic_service.generate_infographic(payload.notebook_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

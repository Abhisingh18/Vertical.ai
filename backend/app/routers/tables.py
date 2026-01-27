from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from ..services.table_service import table_service
import traceback

router = APIRouter()

class GenerateTableRequest(BaseModel):
    notebook_id: str
    prompt: str

@router.post("/generate-table")
async def generate_table(request: GenerateTableRequest):
    try:
        data = await table_service.generate_table(request.notebook_id, request.prompt)
        return data
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

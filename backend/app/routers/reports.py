from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.report_service import report_service
import traceback

router = APIRouter()

class GenerateReportRequest(BaseModel):
    notebook_id: str
    report_type: str
    topic: str = "" # Optional user guidance

@router.post("/generate-report")
async def generate_report(request: GenerateReportRequest):
    try:
        data = await report_service.generate_report(request.notebook_id, request.report_type, request.topic)
        return data
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

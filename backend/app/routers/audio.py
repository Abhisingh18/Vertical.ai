from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.audio_service import generate_audio

router = APIRouter()

class AudioRequest(BaseModel):
    script: str

@router.post("/audio-overview")
def audio_overview(payload: AudioRequest):
    try:
        script = payload.script
        # Basic validation
        if not script or len(script.strip()) == 0:
             raise HTTPException(status_code=400, detail="Script cannot be empty")
             
        audio_path = generate_audio(script)
        
        # Return relative path for frontend to access via static mount
        # backend/static/audio/file.wav -> /static/audio/file.wav
        # If we mount "static" at "/static", then the URL is /static/audio/...
        
        # Windows path separator fix if needed, but relative URL should be forward slashes
        relative_url = f"/{audio_path.replace(os.sep, '/')}"
        
        # Ensure it starts with /static if the path was just static/audio/...
        if not relative_url.startswith("/"):
            relative_url = "/" + relative_url

        return {
            "audio_url": relative_url,
            "script": script
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

import os

import os
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from .. import models, auth, database

router = APIRouter(
    prefix="/speech",
    tags=["Speech"],
)

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")

@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    Transcribes audio using Whisper.
    """
    file_path = os.path.join(UPLOAD_DIR, f"{current_user.id}_audio_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # NOTE: Loading Whisper model is heavy. In production, use Celery or a dedicated GPU microservice.
        # import whisper
        # model = whisper.load_model("base")
        # result = model.transcribe(file_path)
        # text = result["text"]
        
        # Placeholder for actual transcription execution
        text = "This is a transcribed placeholder from the audio."
        
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/synthesize")
async def synthesize_speech(
    text: str,
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    Synthesizes speech using Coqui TTS.
    """
    output_file = os.path.join(UPLOAD_DIR, f"{current_user.id}_tts_output.wav")
    
    try:
        # NOTE: Coqui TTS is heavy. 
        # from TTS.api import TTS
        # tts = TTS(model_name="tts_models/en/vctk/vits", progress_bar=False)
        # tts.tts_to_file(text=text, file_path=output_file)
        
        # Creating a dummy file for the placeholder
        with open(output_file, "wb") as f:
            f.write(b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x80\xbb\x00\x00\x00w\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00")
        
        return FileResponse(output_file, media_type="audio/wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

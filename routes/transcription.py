"""
Audio Transcription Route
Transcribes audio files using Groq Whisper API
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from groq import Groq
import os
import tempfile

router = APIRouter(prefix="/api", tags=["transcription"])

# Initialize Groq client
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Supported audio formats
ALLOWED_AUDIO_FORMATS = {
    'mp3', 'mp4', 'm4a', 'wav', 'flac', 'webm', 'ogg', 'mpeg', 'mpga'
}
MAX_AUDIO_SIZE = 25 * 1024 * 1024  # 25MB (Groq's limit)


def is_allowed_audio(filename: str) -> bool:
    """Check if audio file extension is allowed"""
    if '.' not in filename:
        return False
    extension = filename.rsplit('.', 1)[1].lower()
    return extension in ALLOWED_AUDIO_FORMATS


@router.post("/transcribe")
async def transcribe_audio(audio: UploadFile = File(...)):
    """
    Transcribe audio file to text using Groq Whisper
    
    **Supported formats:** MP3, MP4, M4A, WAV, FLAC, WEBM, OGG
    **Max size:** 25MB
    
    **Request:**
    - audio: Audio file
    
    **Response:**
    ```json
    {
      "success": true,
      "text": "Transcribed text here",
      "language": "en"
    }
    ```
    """
    
    # Validate file
    if not audio.filename:
        raise HTTPException(status_code=400, detail="No audio file provided")
    
    if not is_allowed_audio(audio.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Audio format not supported. Allowed formats: {', '.join(ALLOWED_AUDIO_FORMATS)}"
        )
    
    try:
        # Read audio file
        audio_bytes = await audio.read()
        
        # Check file size
        if len(audio_bytes) > MAX_AUDIO_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"Audio file too large. Maximum size: {MAX_AUDIO_SIZE / (1024*1024)}MB"
            )
        
        print(f"📁 Received audio: {audio.filename}, size: {len(audio_bytes)} bytes")
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{audio.filename.split('.')[-1]}") as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_file_path = tmp_file.name
        
        print(f"💾 Saved to temp file: {tmp_file_path}")
        
        try:
            # Transcribe using Groq Whisper
            print("🎤 Calling Groq Whisper API...")
            
            with open(tmp_file_path, "rb") as audio_file:
                transcription = groq_client.audio.transcriptions.create(
                    file=(audio.filename, audio_file.read()),
                    model="whisper-large-v3-turbo",
                    response_format="verbose_json",
                    language="en",
                    temperature=0.0
                )
            
            print(f"✅ Transcription successful!")
            print(f"📝 Text: {transcription.text}")
            
            # Clean up temp file
            os.unlink(tmp_file_path)
            
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "text": transcription.text,
                    "language": transcription.language if hasattr(transcription, 'language') else "en",
                    "duration": transcription.duration if hasattr(transcription, 'duration') else None
                }
            )
            
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
            raise e
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Transcription error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to transcribe audio: {str(e)}"
        )


@router.get("/transcribe/health")
async def transcription_health_check():
    """Check if transcription service is working"""
    return {
        "status": "healthy",
        "service": "audio-transcription",
        "model": "whisper-large-v3-turbo",
        "max_file_size": f"{MAX_AUDIO_SIZE / (1024*1024)}MB",
        "supported_formats": list(ALLOWED_AUDIO_FORMATS)
    }
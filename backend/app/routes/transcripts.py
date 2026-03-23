from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.schemas.transcript import TranscriptResponse
from app.services.storage import FileStorageService, get_file_storage_service
from app.services.transcription import TranscriptionService, get_transcription_service


router = APIRouter(prefix="/transcripts", tags=["transcripts"])


@router.post(
    "/",
    response_model=TranscriptResponse,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Upload audio and start transcription",
)
async def create_transcript(
    audio_file: UploadFile = File(...),
    storage_service: FileStorageService = Depends(get_file_storage_service),
    transcription_service: TranscriptionService = Depends(get_transcription_service),
) -> TranscriptResponse:
    if not audio_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must include a filename.",
        )

    saved_audio = await storage_service.save_upload(audio_file)

    try:
        transcript_record = await transcription_service.transcribe(saved_audio)
    except NotImplementedError as exc:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=str(exc),
        ) from exc

    return TranscriptResponse.model_validate(transcript_record)

from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.schemas.transcript import TranscriptAmendmentRequest, TranscriptionDocument
from app.services.storage import FileStorageService, get_file_storage_service
from app.services.transcript_store import (
    TranscriptStoreService,
    get_transcript_store_service,
)
from app.services.transcription import TranscriptionService, get_transcription_service


router = APIRouter(prefix="/transcripts", tags=["transcripts"])
ALLOWED_AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".mp4", ".mpeg", ".webm", ".ogg"}


@router.post(
    "/",
    response_model=TranscriptionDocument,
    status_code=status.HTTP_201_CREATED,
    summary="Upload audio, transcribe it, and save transcript JSON locally",
)
async def create_transcript(
    audio_file: UploadFile = File(...),
    storage_service: FileStorageService = Depends(get_file_storage_service),
    transcription_service: TranscriptionService = Depends(get_transcription_service),
    transcript_store: TranscriptStoreService = Depends(get_transcript_store_service),
) -> TranscriptionDocument:
    if not audio_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must include a filename.",
        )

    suffix = Path(audio_file.filename).suffix.lower()
    if suffix not in ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported audio file type.",
        )

    saved_audio = await storage_service.save_upload(audio_file)

    if saved_audio.size_bytes == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded audio file is empty.",
        )

    try:
        document = await transcription_service.transcribe(saved_audio)
    except NotImplementedError as exc:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    return transcript_store.save(document)


@router.put(
    "/{transcript_id}",
    response_model=TranscriptionDocument,
    summary="Amend transcript text and save review changes",
)
async def amend_transcript(
    transcript_id: str,
    amendment: TranscriptAmendmentRequest,
    transcript_store: TranscriptStoreService = Depends(get_transcript_store_service),
) -> TranscriptionDocument:
    try:
        return transcript_store.amend(transcript_id, amendment)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transcript not found.",
        ) from exc

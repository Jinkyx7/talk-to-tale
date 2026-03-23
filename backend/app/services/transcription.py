from pathlib import Path
from typing import Protocol

from app.core.config import get_settings
from app.schemas.transcript import SavedAudioFile, TranscriptResponse
from app.utils.files import ensure_directory


class TranscriptionBackend(Protocol):
    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptResponse:
        ...


class PlaceholderTranscriptionBackend:
    def __init__(self, transcripts_dir: Path) -> None:
        self.transcripts_dir = ensure_directory(transcripts_dir)

    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptResponse:
        raise NotImplementedError(
            "Transcription backend is not implemented yet. Replace the placeholder backend in app.services.transcription."
        )


class TranscriptionService:
    def __init__(self, backend: TranscriptionBackend) -> None:
        self.backend = backend

    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptResponse:
        return await self.backend.transcribe(audio_file)


def get_transcription_service() -> TranscriptionService:
    settings = get_settings()
    backend = PlaceholderTranscriptionBackend(settings.transcripts_dir)
    return TranscriptionService(backend)

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class SavedAudioFile(BaseModel):
    stored_filename: str
    original_filename: str
    stored_path: str
    size_bytes: int
    content_type: str | None = None


class AudioUploadResponse(BaseModel):
    filename: str
    stored_filename: str
    stored_path: str
    size_bytes: int
    content_type: str | None = None
    message: str = "Audio uploaded successfully."


class TranscriptSegment(BaseModel):
    segment_id: int
    start_ms: int | None = None
    end_ms: int | None = None
    text: str
    speaker: str | None = None
    confidence: float | None = None


class TranscriptMetadata(BaseModel):
    source_audio_path: str
    source_filename: str
    language: str = "zh"
    backend: str
    model_name: str
    duration_ms: int | None = None
    sample_rate: int | None = None
    extra: dict[str, Any] = Field(default_factory=dict)


class CorrectionEntry(BaseModel):
    edited_at: datetime
    text: str
    note: str | None = None


class TranscriptionDocument(BaseModel):
    transcript_id: str
    text: str
    segments: list[TranscriptSegment] = Field(default_factory=list)
    metadata: TranscriptMetadata
    review_status: str = "needs_review"
    corrections: list[CorrectionEntry] = Field(default_factory=list)
    transcript_path: str | None = None


class TranscriptAmendmentRequest(BaseModel):
    text: str
    note: str | None = None
    review_status: str = "reviewed"


class TranscriptResponse(BaseModel):
    filename: str
    transcript: str = Field(default="", description="Transcript text output.")
    language: str = Field(default="zh", description="Language code for the transcript.")
    transcript_path: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

from typing import Any

from pydantic import BaseModel, Field


class SavedAudioFile(BaseModel):
    original_filename: str
    stored_path: str
    content_type: str | None = None


class TranscriptResponse(BaseModel):
    filename: str
    transcript: str = Field(default="", description="Transcript text output.")
    language: str = Field(default="zh", description="Language code for the transcript.")
    transcript_path: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

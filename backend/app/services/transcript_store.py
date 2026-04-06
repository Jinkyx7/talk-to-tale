import json
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import get_settings
from app.schemas.transcript import (
    CorrectionEntry,
    TranscriptAmendmentRequest,
    TranscriptionDocument,
)
from app.utils.files import ensure_directory


class TranscriptStoreService:
    def __init__(self, transcripts_dir: Path) -> None:
        self.transcripts_dir = ensure_directory(transcripts_dir)

    def save(self, document: TranscriptionDocument) -> TranscriptionDocument:
        path = self.transcripts_dir / f"{document.transcript_id}.json"
        document.transcript_path = str(path)
        path.write_text(
            json.dumps(document.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return document

    def load(self, transcript_id: str) -> TranscriptionDocument:
        path = self.transcripts_dir / f"{transcript_id}.json"
        return TranscriptionDocument.model_validate_json(path.read_text(encoding="utf-8"))

    def amend(
        self,
        transcript_id: str,
        amendment: TranscriptAmendmentRequest,
    ) -> TranscriptionDocument:
        document = self.load(transcript_id)
        document.text = amendment.text
        document.review_status = amendment.review_status
        document.corrections.append(
            CorrectionEntry(
                edited_at=datetime.now(timezone.utc),
                text=amendment.text,
                note=amendment.note,
            )
        )
        return self.save(document)


def get_transcript_store_service() -> TranscriptStoreService:
    settings = get_settings()
    return TranscriptStoreService(settings.transcripts_dir)

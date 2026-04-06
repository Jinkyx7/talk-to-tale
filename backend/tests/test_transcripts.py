from pathlib import Path

from app.schemas.transcript import (
    SavedAudioFile,
    TranscriptAmendmentRequest,
    TranscriptMetadata,
    TranscriptionDocument,
)
from app.services.transcription import TranscriptionService


class FakeTranscriptionBackend:
    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptionDocument:
        return TranscriptionDocument(
            transcript_id="test-transcript-id",
            text="你好，外婆。",
            metadata=TranscriptMetadata(
                source_audio_path=audio_file.stored_path,
                source_filename=audio_file.original_filename,
                backend="funasr",
                model_name="fake-funasr-model",
                extra={
                    "vad_model": "fsmn-vad",
                    "punc_model": "ct-punc",
                },
            ),
        )


def override_transcription_service() -> TranscriptionService:
    return TranscriptionService(FakeTranscriptionBackend())


def test_create_transcript_uploads_audio_transcribes_and_saves_json(client) -> None:
    from app.main import app
    from app.services.transcription import get_transcription_service

    app.dependency_overrides[get_transcription_service] = override_transcription_service
    response = client.post(
        "/api/v1/transcripts/",
        files={"audio_file": ("sample.wav", b"fake-audio-content", "audio/wav")},
    )

    assert response.status_code == 201

    payload = response.json()
    assert payload["text"] == "你好，外婆。"
    assert payload["review_status"] == "needs_review"
    assert payload["metadata"]["backend"] == "funasr"
    assert payload["metadata"]["extra"]["vad_model"] == "fsmn-vad"
    assert payload["metadata"]["extra"]["punc_model"] == "ct-punc"

    transcript_path = Path(payload["transcript_path"])
    assert transcript_path.exists()
    saved_payload = transcript_path.read_text(encoding="utf-8")
    assert "你好，外婆。" in saved_payload

    saved_audio_path = Path(payload["metadata"]["source_audio_path"])
    assert saved_audio_path.exists()
    assert saved_audio_path.read_bytes() == b"fake-audio-content"


def test_create_transcript_rejects_unsupported_file_type(client) -> None:
    response = client.post(
        "/api/v1/transcripts/",
        files={"audio_file": ("notes.txt", b"not-audio", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported audio file type."


def test_amend_transcript_updates_saved_json(client) -> None:
    from app.main import app
    from app.services.transcription import get_transcription_service

    app.dependency_overrides[get_transcription_service] = override_transcription_service
    create_response = client.post(
        "/api/v1/transcripts/",
        files={"audio_file": ("sample.wav", b"fake-audio-content", "audio/wav")},
    )
    transcript_id = create_response.json()["transcript_id"]

    response = client.put(
        f"/api/v1/transcripts/{transcript_id}",
        json=TranscriptAmendmentRequest(
            text="你好，外婆。我改过这一版。",
            note="Fixed wording after review.",
            review_status="reviewed",
        ).model_dump(mode="json"),
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["text"] == "你好，外婆。我改过这一版。"
    assert payload["review_status"] == "reviewed"
    assert len(payload["corrections"]) == 1
    assert payload["corrections"][0]["note"] == "Fixed wording after review."

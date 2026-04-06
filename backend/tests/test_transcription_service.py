from app.schemas.transcript import SavedAudioFile
from app.services.transcription import FunASRTranscriptionBackend


def test_funasr_backend_normalizes_result_with_segments(tmp_path) -> None:
    backend = FunASRTranscriptionBackend(
        transcripts_dir=tmp_path / "transcripts",
        model_name="test-model",
    )
    saved_audio = SavedAudioFile(
        stored_filename="sample.wav",
        original_filename="sample.wav",
        stored_path=str(tmp_path / "sample.wav"),
        size_bytes=128,
        content_type="audio/wav",
    )

    raw_result = [
        {
            "text": "你好。今天很开心。",
            "sample_rate": 16000,
            "audio_length": 3200,
            "sentence_info": [
                {"start": 0, "end": 1200, "text": "你好。", "confidence": 0.98},
                {"start": 1200, "end": 3200, "text": "今天很开心。", "confidence": 0.95},
            ],
        }
    ]

    document = backend._normalize_result(saved_audio, raw_result)

    assert document.text == "你好。今天很开心。"
    assert len(document.segments) == 2
    assert document.segments[0].start_ms == 0
    assert document.segments[1].end_ms == 3200
    assert document.metadata.backend == "funasr"
    assert document.metadata.model_name == "test-model"


def test_funasr_backend_handles_missing_sentence_info(tmp_path) -> None:
    backend = FunASRTranscriptionBackend(
        transcripts_dir=tmp_path / "transcripts",
        model_name="test-model",
    )
    saved_audio = SavedAudioFile(
        stored_filename="sample.wav",
        original_filename="sample.wav",
        stored_path=str(tmp_path / "sample.wav"),
        size_bytes=128,
        content_type="audio/wav",
    )

    document = backend._normalize_result(saved_audio, {"text": "只有全文"})

    assert document.text == "只有全文"
    assert document.segments == []
    assert document.metadata.extra["has_sentence_info"] is False

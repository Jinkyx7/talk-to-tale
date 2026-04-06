from importlib import import_module
from pathlib import Path
from typing import Any, Protocol
from uuid import uuid4

from fastapi.concurrency import run_in_threadpool

from app.core.config import get_settings
from app.schemas.transcript import (
    SavedAudioFile,
    TranscriptMetadata,
    TranscriptSegment,
    TranscriptResponse,
    TranscriptionDocument,
)
from app.utils.files import ensure_directory


class TranscriptionBackend(Protocol):
    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptionDocument:
        ...


class PlaceholderTranscriptionBackend:
    def __init__(self, transcripts_dir: Path) -> None:
        self.transcripts_dir = ensure_directory(transcripts_dir)

    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptionDocument:
        raise NotImplementedError(
            "Transcription backend is not implemented yet. Replace the placeholder backend in app.services.transcription."
        )


class FunASRTranscriptionBackend:
    def __init__(
        self,
        transcripts_dir: Path,
        model_name: str,
        vad_model: str | None = None,
        punc_model: str | None = None,
        spk_model: str | None = None,
    ) -> None:
        self.transcripts_dir = ensure_directory(transcripts_dir)
        self.model_name = model_name
        self.vad_model = vad_model
        self.punc_model = punc_model
        self.spk_model = spk_model
        self._model: Any | None = None

    def _load_model(self) -> Any:
        if self._model is not None:
            return self._model

        try:
            auto_module = import_module("funasr")
        except ImportError as exc:
            raise RuntimeError(
                "funASR is not installed. Install it before enabling the funASR transcription backend."
            ) from exc

        self._model = auto_module.AutoModel(
            model=self.model_name,
            vad_model=self.vad_model,
            punc_model=self.punc_model,
            spk_model=self.spk_model,
        )
        return self._model

    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptionDocument:
        model = self._load_model()
        raw_result = await run_in_threadpool(model.generate, input=audio_file.stored_path)
        return self._normalize_result(audio_file, raw_result)

    def _normalize_result(
        self,
        audio_file: SavedAudioFile,
        raw_result: Any,
    ) -> TranscriptionDocument:
        result_list = raw_result if isinstance(raw_result, list) else [raw_result]
        first_result = result_list[0] if result_list else {}
        text = str(first_result.get("text", "")).strip()

        segments: list[TranscriptSegment] = []
        raw_sentences = first_result.get("sentence_info") or []
        for index, sentence in enumerate(raw_sentences):
            segments.append(
                TranscriptSegment(
                    segment_id=index,
                    start_ms=self._coerce_int(sentence.get("start")),
                    end_ms=self._coerce_int(sentence.get("end")),
                    text=str(sentence.get("text", "")).strip(),
                    speaker=self._coerce_speaker(sentence),
                    confidence=self._coerce_float(sentence.get("confidence")),
                )
            )

        metadata = TranscriptMetadata(
            source_audio_path=audio_file.stored_path,
            source_filename=audio_file.original_filename,
            backend="funasr",
            model_name=self.model_name,
            duration_ms=self._coerce_int(first_result.get("audio_length")),
            sample_rate=self._coerce_int(first_result.get("sample_rate")),
            extra={
                "raw_result_count": len(result_list),
                "has_sentence_info": bool(raw_sentences),
                "vad_model": self.vad_model,
                "punc_model": self.punc_model,
                "spk_model": self.spk_model,
            },
        )

        return TranscriptionDocument(
            transcript_id=uuid4().hex,
            text=text,
            segments=segments,
            metadata=metadata,
        )

    @staticmethod
    def _coerce_int(value: Any) -> int | None:
        if value is None:
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _coerce_float(value: Any) -> float | None:
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _coerce_speaker(sentence: dict[str, Any]) -> str | None:
        speaker = sentence.get("speaker") or sentence.get("spk")
        if speaker is None:
            return None
        return str(speaker)


class TranscriptionService:
    def __init__(self, backend: TranscriptionBackend) -> None:
        self.backend = backend

    async def transcribe(self, audio_file: SavedAudioFile) -> TranscriptionDocument:
        return await self.backend.transcribe(audio_file)

    async def transcribe_text_only(self, audio_file: SavedAudioFile) -> TranscriptResponse:
        document = await self.transcribe(audio_file)
        return TranscriptResponse(
            filename=audio_file.original_filename,
            transcript=document.text,
            language=document.metadata.language,
            transcript_path=document.transcript_path,
            metadata=document.metadata.model_dump(),
        )


def get_transcription_service() -> TranscriptionService:
    settings = get_settings()
    if settings.transcription_backend.lower() == "funasr":
        backend: TranscriptionBackend = FunASRTranscriptionBackend(
            transcripts_dir=settings.transcripts_dir,
            model_name=settings.funasr_model_name,
            vad_model=settings.funasr_vad_model,
            punc_model=settings.funasr_punc_model,
            spk_model=settings.funasr_spk_model,
        )
    else:
        backend = PlaceholderTranscriptionBackend(settings.transcripts_dir)
    return TranscriptionService(backend)

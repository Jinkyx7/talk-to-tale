from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"


class Settings(BaseSettings):
    app_name: str = "Talk to Tale API"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    uploads_dir: Path = Field(default=DATA_DIR / "uploads")
    transcripts_dir: Path = Field(default=DATA_DIR / "transcripts")
    transcription_backend: str = "funasr"
    funasr_model_name: str = "iic/speech_paraformer-large-vad-punc_asr_nat-zh-cn-16k-common-vocab8404-pytorch"
    funasr_vad_model: str | None = "fsmn-vad"
    funasr_punc_model: str | None = "ct-punc"
    funasr_spk_model: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

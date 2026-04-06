from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.routes import health, transcripts, ui


settings = get_settings()
configure_logging()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Phase 1 backend MVP for audio upload and transcription.",
)

app.include_router(ui.router)
app.include_router(health.router)
app.include_router(transcripts.router, prefix=settings.api_v1_prefix)

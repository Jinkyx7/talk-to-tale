from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


@pytest.fixture(autouse=True)
def isolate_data_dirs(tmp_path: Path) -> Generator[None, None, None]:
    settings = get_settings()
    original_uploads_dir = settings.uploads_dir
    original_transcripts_dir = settings.transcripts_dir

    settings.uploads_dir = tmp_path / "uploads"
    settings.transcripts_dir = tmp_path / "transcripts"

    yield

    settings.uploads_dir = original_uploads_dir
    settings.transcripts_dir = original_transcripts_dir
    app.dependency_overrides.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)

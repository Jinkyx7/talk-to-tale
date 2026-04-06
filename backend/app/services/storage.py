from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings
from app.schemas.transcript import SavedAudioFile
from app.utils.files import ensure_directory


class FileStorageService:
    def __init__(self, uploads_dir: Path) -> None:
        self.uploads_dir = ensure_directory(uploads_dir)

    async def save_upload(self, upload_file: UploadFile) -> SavedAudioFile:
        suffix = Path(upload_file.filename or "").suffix
        stored_name = f"{uuid4().hex}{suffix}"
        destination = self.uploads_dir / stored_name

        content = await upload_file.read()
        destination.write_bytes(content)

        return SavedAudioFile(
            stored_filename=stored_name,
            original_filename=upload_file.filename or stored_name,
            content_type=upload_file.content_type,
            stored_path=str(destination),
            size_bytes=len(content),
        )


def get_file_storage_service() -> FileStorageService:
    settings = get_settings()
    return FileStorageService(settings.uploads_dir)

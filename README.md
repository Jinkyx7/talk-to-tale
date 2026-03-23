# Talk to Tale

Phase 1 backend scaffold for an oral-history assistant focused on Chinese audio transcription.

## Scope

This scaffold only sets up the backend structure for:

- FastAPI app entrypoint
- Health route
- Audio upload route shape
- Local file storage service
- Swappable transcription service interface
- Basic config, logging, and tests

The transcription backend is intentionally a placeholder and returns `501 Not Implemented` until a real Chinese ASR backend is added.

## Project Layout

```text
backend/
  app/
    core/
    routes/
    schemas/
    services/
    utils/
    main.py
  data/
    uploads/
    transcripts/
  tests/
  pyproject.toml
```

## Local Setup

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:

```bash
cd backend
pip install -e ".[dev]"
```

3. Copy environment variables if needed:

```bash
cp .env.example .env
```

4. Start the API:

```bash
uvicorn app.main:app --reload
```

## API Endpoints

- `GET /health`
- `POST /api/v1/transcripts/`

The transcript endpoint currently saves the uploaded file locally, then returns a `501` response because the transcription backend has not been implemented yet.

## Tests

From `backend/`:

```bash
pytest
```

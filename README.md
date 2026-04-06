# Talk to Tale

Phase 1 backend scaffold for an oral-history assistant focused on Chinese audio transcription.

## Scope

This Phase 1 backend now includes:

- FastAPI app entrypoint
- Health route
- Audio upload and transcription endpoint
- Local file storage service
- Swappable transcription service interface with a `funASR` adapter
- Local transcript JSON persistence
- Browser review and amendment page
- Basic config, logging, and tests

The route is wired to a `funASR` backend interface. To run real transcription locally, install the ASR dependency set and configure the model names in `.env`.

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
pip install -e ".[dev,asr]"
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

- `GET /`
- `GET /health`
- `POST /api/v1/transcripts/`
- `PUT /api/v1/transcripts/{transcript_id}`

The transcript endpoint validates a supported audio extension, saves the uploaded file under `backend/data/uploads/`, calls the configured transcription backend, normalizes the result, and saves transcript JSON under `backend/data/transcripts/`.

## Browser Testing

Start the API from `backend/`:

```bash
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/` in your browser. The page provides a simple upload form for testing the audio endpoint.

## Transcription Interface

The service layer includes a `funASR` adapter boundary in [backend/app/services/transcription.py](/Users/jinkyxiang/Documents/Coding-projects/talk-to-tale/backend/app/services/transcription.py). It is designed to normalize model output into:

- full transcript text
- sentence or segment items when available
- metadata about backend, model, audio source, and timing
- review state for later human correction

The frontend at `GET /` now shows:

- upload and transcription
- transcript text in an editable textarea
- metadata cards including backend, model, VAD, and punctuation config
- a save action that writes amendment history back to the transcript JSON

## funASR Notes

The default config enables:

- `FUNASR_VAD_MODEL=fsmn-vad`
- `FUNASR_PUNC_MODEL=ct-punc`

These are passed into the `AutoModel(...)` constructor in the `funASR` adapter.

## Tests

From `backend/`:

```bash
pytest
```

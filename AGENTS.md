# AGENTS.md

## Project

This project is an oral-history assistant for preserving my grandmother's memories through recorded conversations in Chinese. In later phases, it may include speaker diarization, summarization, memory extraction, and book drafting.

## Current phase

We are in Phase 1 only.

Phase 1 goal:
Build a backend MVP that accepts uploaded audio files and returns a transcript.

Do not implement future features yet unless explicitly asked.

## In scope for Phase 1

- Python backend
- FastAPI app
- Audio upload endpoint
- Save uploaded audio locally
- Transcription pipeline for Chinese audio
- Return transcript in JSON
- Save transcript to disk
- Clear project structure
- Basic logging, config, and error handling
- README instructions for local setup and testing

## Out of scope for Phase 1

- Speaker diarization
- Summarization
- Memory extraction
- Story generation
- Book chapter drafting
- Vector database
- Multi-agent workflows
- Frontend UI unless explicitly requested
- Authentication
- Cloud deployment

## Engineering preferences

- Prefer simple, readable code over clever code
- Keep architecture modular
- Separate routes, services, models, and utils
- Avoid overengineering
- Use environment variables for configuration
- Add comments only where they help clarity
- Make the code easy for a beginner/intermediate developer to understand and extend
- Do not introduce unnecessary dependencies

## Expected backend structure

Use a structure similar to:

backend/
app/
main.py
routes/
services/
schemas/
core/
utils/
data/
uploads/
transcripts/
tests/

Adjust only if there is a strong reason.

## Implementation behavior

When working on tasks:

1. First inspect the existing codebase
2. Make a short plan
3. Implement only the requested scope
4. Run relevant checks/tests when possible
5. Explain what was changed and any assumptions
6. Do not silently add future-phase features

## Transcription guidance

Prioritize a design that can later swap transcription backends easily.
Encapsulate transcription logic behind a service interface.
Even if a placeholder is used first, structure it so a real Chinese ASR model can be added later.

## Output expectations

For each processed file, aim to produce:

- original uploaded audio file
- transcript text
- transcript JSON metadata if useful

## Communication

If a task is too large, break it into smaller implementation steps.
Prefer incremental progress with working code.

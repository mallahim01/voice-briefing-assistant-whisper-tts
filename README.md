# Voice Briefing Assistant

A simple FastAPI backend that turns uploaded audio into a transcript, structured summary, action items, and a spoken voice briefing using OpenAI speech-to-text, LLM summarization, and text-to-speech APIs.

This is a portfolio project for demonstrating an end-to-end voice intelligence workflow without adding frontend complexity, authentication, or production infrastructure.

## Why Voice Intelligence Workflows Matter

Teams generate valuable information in calls, meetings, interviews, and support conversations, but audio is hard to scan and reuse. Voice intelligence workflows make spoken content searchable, structured, and actionable by converting recordings into transcripts, summaries, decisions, follow-ups, and audio briefings that can be shared quickly.

## Features

- Upload audio and transcribe it with OpenAI speech-to-text.
- Save transcripts and metadata locally.
- Analyze transcript text into structured JSON.
- Extract summaries, key points, action items, decisions, and a follow-up email draft.
- Generate a spoken MP3 briefing from summary text.
- Run the complete workflow from a single pipeline endpoint.
- View local processing history.

## Architecture

```mermaid
flowchart LR
    A[Audio File] --> B[FastAPI API]
    B --> C[Transcription Service]
    C --> D[LLM Summary Service]
    D --> E[TTS Service]
    E --> F[Local Storage]
    F --> G[Response]
```

## Project Structure

```text
app/
  main.py
  config.py
  schemas.py
  transcription_service.py
  summarization_service.py
  tts_service.py
  storage_service.py
  routes/
    audio.py
    health.py
outputs/
  transcripts/
  briefings/
  metadata/
examples/
  sample_transcript.txt
  sample_summary.json
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Health check |
| POST | `/audio/transcribe` | Upload audio and return a transcript |
| POST | `/audio/analyze` | Analyze transcript text or a saved transcript ID |
| POST | `/audio/generate-briefing` | Generate an MP3 voice briefing |
| POST | `/audio/pipeline` | Run transcription, analysis, and briefing generation |
| GET | `/audio/history` | List locally saved transcripts, briefings, and metadata |

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create your local environment file:

```bash
copy .env.example .env
```

Set your API key:

```env
OPENAI_API_KEY=your_api_key_here
TRANSCRIPTION_MODEL=whisper-1
SUMMARY_MODEL=gpt-4o-mini
TTS_MODEL=gpt-4o-mini-tts
DEFAULT_VOICE=coral
OUTPUT_DIR=outputs
```

Run the API:

```bash
python -m uvicorn app.main:app --reload
```

Open the interactive API docs:

```text
http://127.0.0.1:8000/docs
```

## Example Requests

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Transcribe audio:

```bash
curl -X POST http://127.0.0.1:8000/audio/transcribe \
  -F "audio_file=@examples/sample_audio.mp3"
```

Analyze transcript text:

```bash
curl -X POST http://127.0.0.1:8000/audio/analyze \
  -H "Content-Type: application/json" \
  -d "{\"transcript_text\":\"Maya discussed the support call review workflow. Jordan will review the API by Friday.\"}"
```

Analyze a saved transcript:

```bash
curl -X POST http://127.0.0.1:8000/audio/analyze \
  -H "Content-Type: application/json" \
  -d "{\"transcript_id\":\"20260614091500-a1b2c3d4\"}"
```

Generate a voice briefing:

```bash
curl -X POST http://127.0.0.1:8000/audio/generate-briefing \
  -H "Content-Type: application/json" \
  -d "{\"summary_text\":\"The team agreed to build a simple voice intelligence demo. Maya will prepare sample audio and Jordan will review the API by Friday.\",\"voice\":\"coral\"}"
```

Run the full pipeline:

```bash
curl -X POST http://127.0.0.1:8000/audio/pipeline \
  -F "audio_file=@examples/sample_audio.mp3"
```

View local history:

```bash
curl http://127.0.0.1:8000/audio/history
```

## Example Transcript

See [`examples/sample_transcript.txt`](examples/sample_transcript.txt).

```text
Maya: Thanks for joining. The customer support team needs a faster way to review long call recordings.
Jordan: The main pain point is that managers spend hours listening to calls before they can identify coaching opportunities.
Maya: We should build a first version that transcribes uploaded audio, summarizes the call, extracts follow-up actions, and creates a short voice briefing.
```

## Example Summary JSON

See [`examples/sample_summary.json`](examples/sample_summary.json).

```json
{
  "short_summary": "The team agreed to build a simple voice intelligence demo that transcribes call recordings, summarizes them, extracts follow-up actions, and generates a short spoken briefing.",
  "key_points": [
    "Support managers spend too much time reviewing long call recordings.",
    "The first version should focus on upload, transcription, summarization, action extraction, and voice briefing generation."
  ],
  "action_items": [
    "Maya will prepare sample audio.",
    "Priya will validate transcript quality.",
    "Jordan will review the API by Friday."
  ],
  "decisions": [
    "Build a simple first version using local file storage."
  ],
  "follow_up_email_draft": "Subject: Voice Intelligence Demo Next Steps..."
}
```

## Example Voice Briefing Output

Generated voice briefings are saved locally:

```text
outputs/briefings/20260614091500-a1b2c3d4.mp3
```

## Production Improvements

- Speaker diarization
- Real-time transcription
- Long audio chunking
- Background job queue
- Cloud storage
- Web dashboard
- Meeting platform integrations
- Multi-language support
- Human review workflow
- Better evaluation of transcript accuracy

## Notes

This project intentionally uses sample or mock audio only. Do not commit `.env`, private audio, private prompts, secrets, or private company data.

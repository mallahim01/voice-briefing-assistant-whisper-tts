from fastapi import FastAPI

from app.config import get_settings
from app.routes import audio, health
from app.storage_service import StorageService

app = FastAPI(
    title="Voice Briefing Assistant",
    description="Transcribe audio, generate structured summaries, and create voice briefings.",
    version="0.1.0",
)

app.include_router(health.router)
app.include_router(audio.router)


@app.on_event("startup")
def startup() -> None:
    StorageService(get_settings()).ensure_directories()

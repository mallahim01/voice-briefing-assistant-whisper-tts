from openai import OpenAI

from app.config import Settings
from app.schemas import BriefingRequest, BriefingResponse
from app.storage_service import StorageService


class TTSService:
    def __init__(self, settings: Settings, storage: StorageService) -> None:
        self.settings = settings
        self.storage = storage
        self.client = OpenAI(api_key=settings.openai_api_key)

    def generate_briefing(self, request: BriefingRequest) -> BriefingResponse:
        briefing_id = self.storage.new_id()
        voice = request.voice or self.settings.default_voice
        audio_path = self.storage.briefing_path(briefing_id)
        with self.client.audio.speech.with_streaming_response.create(
            model=self.settings.tts_model,
            voice=voice,
            input=request.summary_text,
        ) as response:
            response.stream_to_file(audio_path)

        self.storage.save_metadata(
            briefing_id,
            {
                "type": "briefing",
                "tts_model": self.settings.tts_model,
                "voice": voice,
                "instructions": request.instructions,
                "audio_path": str(audio_path),
            },
        )
        return BriefingResponse(
            briefing_id=briefing_id,
            audio_path=audio_path,
            voice=voice,
            model=self.settings.tts_model,
        )

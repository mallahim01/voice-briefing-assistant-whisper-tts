from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from openai import OpenAI

from app.config import Settings
from app.schemas import TranscriptionResponse
from app.storage_service import StorageService


class TranscriptionService:
    def __init__(self, settings: Settings, storage: StorageService) -> None:
        self.settings = settings
        self.storage = storage
        self.client = OpenAI(api_key=settings.openai_api_key)

    async def transcribe(self, audio_file: UploadFile) -> TranscriptionResponse:
        if not audio_file.filename:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Audio filename is required.")

        suffix = Path(audio_file.filename).suffix or ".audio"
        temp_path = self.storage.output_dir / f"upload-{self.storage.new_id()}{suffix}"
        try:
            content = await audio_file.read()
            temp_path.write_bytes(content)
            with temp_path.open("rb") as file_handle:
                result = self.client.audio.transcriptions.create(
                    model=self.settings.transcription_model,
                    file=file_handle,
                )

            transcript_id = self.storage.new_id()
            transcript = result.text
            transcript_path = self.storage.save_transcript(transcript_id, transcript)
            metadata_path = self.storage.save_metadata(
                transcript_id,
                {
                    "type": "transcription",
                    "source_filename": audio_file.filename,
                    "transcription_model": self.settings.transcription_model,
                    "transcript_path": str(transcript_path),
                },
            )
            return TranscriptionResponse(
                transcript_id=transcript_id,
                transcript=transcript,
                transcript_path=transcript_path,
                metadata_path=metadata_path,
            )
        finally:
            if temp_path.exists():
                temp_path.unlink()

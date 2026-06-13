from fastapi import HTTPException, status
from openai import OpenAI

from app.config import Settings
from app.schemas import AnalysisRequest, SummaryResult
from app.storage_service import StorageService


class SummarizationService:
    def __init__(self, settings: Settings, storage: StorageService) -> None:
        self.settings = settings
        self.storage = storage
        self.client = OpenAI(api_key=settings.openai_api_key)

    def analyze(self, request: AnalysisRequest) -> SummaryResult:
        transcript = self._resolve_transcript(request)
        response = self.client.beta.chat.completions.parse(
            model=self.settings.summary_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You turn meeting or briefing transcripts into concise structured JSON. "
                        "Keep the output practical, specific, and suitable for a voice intelligence portfolio demo."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Analyze this transcript:\n\n{transcript}",
                },
            ],
            response_format=SummaryResult,
        )
        result = response.choices[0].message.parsed
        if result is None:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="The summary model did not return structured output.",
            )
        return result

    def _resolve_transcript(self, request: AnalysisRequest) -> str:
        if request.transcript_text:
            return request.transcript_text
        if request.transcript_id:
            try:
                return self.storage.read_transcript(request.transcript_id)
            except FileNotFoundError as exc:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide transcript_text or transcript_id.",
        )

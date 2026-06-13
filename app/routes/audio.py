from fastapi import APIRouter, Depends, File, UploadFile

from app.config import Settings, get_settings
from app.schemas import (
    AnalysisRequest,
    BriefingRequest,
    BriefingResponse,
    HistoryResponse,
    PipelineResponse,
    SummaryResult,
    TranscriptionResponse,
)
from app.storage_service import StorageService
from app.summarization_service import SummarizationService
from app.transcription_service import TranscriptionService
from app.tts_service import TTSService

router = APIRouter(prefix="/audio", tags=["audio"])


def get_storage(settings: Settings = Depends(get_settings)) -> StorageService:
    return StorageService(settings)


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    audio_file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
    storage: StorageService = Depends(get_storage),
) -> TranscriptionResponse:
    return await TranscriptionService(settings, storage).transcribe(audio_file)


@router.post("/analyze", response_model=SummaryResult)
def analyze_audio(
    request: AnalysisRequest,
    settings: Settings = Depends(get_settings),
    storage: StorageService = Depends(get_storage),
) -> SummaryResult:
    return SummarizationService(settings, storage).analyze(request)


@router.post("/generate-briefing", response_model=BriefingResponse)
def generate_briefing(
    request: BriefingRequest,
    settings: Settings = Depends(get_settings),
    storage: StorageService = Depends(get_storage),
) -> BriefingResponse:
    return TTSService(settings, storage).generate_briefing(request)


@router.post("/pipeline", response_model=PipelineResponse)
async def audio_pipeline(
    audio_file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
    storage: StorageService = Depends(get_storage),
) -> PipelineResponse:
    transcript = await TranscriptionService(settings, storage).transcribe(audio_file)
    summary = SummarizationService(settings, storage).analyze(
        AnalysisRequest(transcript_text=transcript.transcript)
    )
    briefing_text = (
        f"Summary: {summary.short_summary}\n\n"
        f"Key points: {'; '.join(summary.key_points)}\n\n"
        f"Action items: {'; '.join(summary.action_items)}"
    )
    briefing = TTSService(settings, storage).generate_briefing(BriefingRequest(summary_text=briefing_text))
    return PipelineResponse(transcript=transcript, summary=summary, briefing=briefing)


@router.get("/history", response_model=HistoryResponse)
def history(storage: StorageService = Depends(get_storage)) -> HistoryResponse:
    return HistoryResponse(items=storage.list_history())

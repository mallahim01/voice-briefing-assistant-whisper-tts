from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str


class TranscriptionResponse(BaseModel):
    transcript_id: str
    transcript: str
    transcript_path: Path
    metadata_path: Path


class AnalysisRequest(BaseModel):
    transcript_text: str | None = None
    transcript_id: str | None = None


class SummaryResult(BaseModel):
    short_summary: str
    key_points: list[str] = Field(default_factory=list)
    action_items: list[str] = Field(default_factory=list)
    decisions: list[str] = Field(default_factory=list)
    follow_up_email_draft: str


class BriefingRequest(BaseModel):
    summary_text: str
    voice: str | None = None
    instructions: str | None = None


class BriefingResponse(BaseModel):
    briefing_id: str
    audio_path: Path
    voice: str
    model: str


class PipelineResponse(BaseModel):
    transcript: TranscriptionResponse
    summary: SummaryResult
    briefing: BriefingResponse


class HistoryItem(BaseModel):
    id: str
    kind: Literal["transcript", "briefing", "metadata"]
    path: Path
    created_at: str | None = None
    size_bytes: int


class HistoryResponse(BaseModel):
    items: list[HistoryItem]

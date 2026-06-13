import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from app.config import Settings
from app.schemas import HistoryItem


class StorageService:
    def __init__(self, settings: Settings) -> None:
        self.output_dir = settings.output_dir
        self.transcripts_dir = self.output_dir / "transcripts"
        self.briefings_dir = self.output_dir / "briefings"
        self.metadata_dir = self.output_dir / "metadata"
        self.ensure_directories()

    def ensure_directories(self) -> None:
        for directory in (self.transcripts_dir, self.briefings_dir, self.metadata_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def new_id(self) -> str:
        return datetime.now(UTC).strftime("%Y%m%d%H%M%S") + "-" + uuid4().hex[:8]

    def save_transcript(self, transcript_id: str, transcript: str) -> Path:
        path = self.transcripts_dir / f"{transcript_id}.txt"
        path.write_text(transcript, encoding="utf-8")
        return path

    def read_transcript(self, transcript_id: str) -> str:
        path = self.transcripts_dir / f"{transcript_id}.txt"
        if not path.exists():
            raise FileNotFoundError(f"Transcript ID not found: {transcript_id}")
        return path.read_text(encoding="utf-8")

    def save_metadata(self, item_id: str, metadata: dict) -> Path:
        payload = {"id": item_id, "created_at": datetime.now(UTC).isoformat(), **metadata}
        path = self.metadata_dir / f"{item_id}.json"
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path

    def briefing_path(self, briefing_id: str) -> Path:
        return self.briefings_dir / f"{briefing_id}.mp3"

    def list_history(self) -> list[HistoryItem]:
        items: list[HistoryItem] = []
        for kind, directory in (
            ("transcript", self.transcripts_dir),
            ("briefing", self.briefings_dir),
            ("metadata", self.metadata_dir),
        ):
            generated_files = [path for path in directory.glob("*") if path.is_file() and path.name != ".gitkeep"]
            for path in sorted(generated_files, key=lambda p: p.stat().st_mtime, reverse=True):
                stat = path.stat()
                items.append(
                    HistoryItem(
                        id=path.stem,
                        kind=kind,
                        path=path,
                        created_at=datetime.fromtimestamp(stat.st_mtime, UTC).isoformat(),
                        size_bytes=stat.st_size,
                    )
                )
        return sorted(items, key=lambda item: item.created_at or "", reverse=True)

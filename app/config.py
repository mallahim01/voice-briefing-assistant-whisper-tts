from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    transcription_model: str = Field(default="whisper-1", alias="TRANSCRIPTION_MODEL")
    summary_model: str = Field(default="gpt-4o-mini", alias="SUMMARY_MODEL")
    tts_model: str = Field(default="gpt-4o-mini-tts", alias="TTS_MODEL")
    default_voice: str = Field(default="coral", alias="DEFAULT_VOICE")
    output_dir: Path = Field(default=Path("outputs"), alias="OUTPUT_DIR")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()

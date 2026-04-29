from typing import Optional

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )

    telegram_bot_token: str = Field(alias="TELEGRAM_BOT_TOKEN")
    openai_api_key: str = Field(alias="OPENAI_API_KEY")
    openai_base_url: Optional[AnyHttpUrl] = Field(default=None, alias="OPENAI_BASE_URL")
    openai_transcribe_model: str = Field(
        default="gpt-4o-mini-transcribe",
        alias="OPENAI_TRANSCRIBE_MODEL",
    )
    volc_app_id: str = Field(default="", alias="VOLC_APP_ID")
    volc_access_token: str = Field(default="", alias="VOLC_ACCESS_TOKEN")
    volc_secret_key: str = Field(default="", alias="VOLC_SECRET_KEY")
    volc_asr_url: str = Field(
        default="wss://openspeech.bytedance.com/api/v3/sauc/bigmodel_async",
        alias="VOLC_ASR_URL",
    )
    volc_asr_resource_id: str = Field(
        default="volc.seedasr.sauc.duration",
        alias="VOLC_ASR_RESOURCE_ID",
    )
    max_file_size_mb: int = Field(default=20, alias="MAX_FILE_SIZE_MB")

    @field_validator("telegram_bot_token", "openai_api_key", "openai_transcribe_model")
    @classmethod
    def required_strings_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("required setting cannot be blank")
        return value

    @field_validator("openai_base_url", mode="before")
    @classmethod
    def blank_base_url_is_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

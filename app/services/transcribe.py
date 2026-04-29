import asyncio
from pathlib import Path
from typing import Any, Optional

from openai import OpenAI

from app.services.language_hint import LanguageMode, language_instruction


class OpenAITranscriptionService:
    def __init__(
        self,
        client: Any,
        model: str = "gpt-4o-mini-transcribe",
    ) -> None:
        self._client = client
        self._model = model

    @classmethod
    def from_api_key(cls, api_key: str) -> "OpenAITranscriptionService":
        return cls(client=OpenAI(api_key=api_key))

    @classmethod
    def from_settings(
        cls,
        api_key: str,
        base_url: Optional[str],
        model: str,
    ) -> "OpenAITranscriptionService":
        kwargs: dict[str, Any] = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        return cls(client=OpenAI(**kwargs), model=model)

    @property
    def model(self) -> str:
        return self._model

    async def transcribe(self, file_path: Path, mode: LanguageMode) -> str:
        return await asyncio.to_thread(self._transcribe_sync, file_path, mode)

    def _transcribe_sync(self, file_path: Path, mode: LanguageMode) -> str:
        kwargs: dict[str, Any] = {"model": self._model}
        instruction = language_instruction(mode)
        if instruction is not None:
            kwargs["prompt"] = f"The spoken language is {instruction}."

        with file_path.open("rb") as audio_file:
            response = self._client.audio.transcriptions.create(file=audio_file, **kwargs)

        return response.text.strip()

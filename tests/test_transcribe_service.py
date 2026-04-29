from pathlib import Path

import pytest

from app.services.language_hint import LanguageMode
from app.services.transcribe import OpenAITranscriptionService


class FakeTranscriptions:
    def __init__(self) -> None:
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        return type("Response", (), {"text": " transcript text "})()


class FakeAudio:
    def __init__(self) -> None:
        self.transcriptions = FakeTranscriptions()


class FakeOpenAIClient:
    def __init__(self) -> None:
        self.audio = FakeAudio()


def test_openai_transcription_service_builds_proxy_client():
    service = OpenAITranscriptionService.from_settings(
        api_key="key",
        base_url="https://api.example.com/v1",
        model="custom-transcribe-model",
    )

    assert service.model == "custom-transcribe-model"


@pytest.mark.asyncio
async def test_openai_transcription_service_passes_language_prompt(tmp_path):
    audio_file = tmp_path / "voice.ogg"
    audio_file.write_bytes(b"audio")
    client = FakeOpenAIClient()
    service = OpenAITranscriptionService(client=client)

    transcript = await service.transcribe(audio_file, LanguageMode.CANTONESE)

    assert transcript == "transcript text"
    assert client.audio.transcriptions.kwargs["model"] == "gpt-4o-mini-transcribe"
    assert client.audio.transcriptions.kwargs["prompt"] == "The spoken language is Cantonese."


@pytest.mark.asyncio
async def test_openai_transcription_service_omits_prompt_for_auto(tmp_path):
    audio_file = tmp_path / "voice.ogg"
    audio_file.write_bytes(b"audio")
    client = FakeOpenAIClient()
    service = OpenAITranscriptionService(client=client)

    await service.transcribe(audio_file, LanguageMode.AUTO)

    assert "prompt" not in client.audio.transcriptions.kwargs

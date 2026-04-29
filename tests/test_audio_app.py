from pathlib import Path

import pytest

from app.bot.audio_app import SpeechToTextBotApp
from app.bot.state import UserLanguageState
from app.services.language_hint import LanguageMode


class FakeDownloader:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.downloaded_file_ids: list[str] = []

    async def download(self, file_id: str) -> Path:
        self.downloaded_file_ids.append(file_id)
        return self.path


class FakeTranscriber:
    def __init__(self, transcript: str) -> None:
        self.transcript = transcript
        self.calls: list[tuple[Path, LanguageMode]] = []

    async def transcribe(self, file_path: Path, mode: LanguageMode) -> str:
        self.calls.append((file_path, mode))
        return self.transcript


@pytest.mark.asyncio
async def test_transcribes_downloaded_audio_with_user_language_mode(tmp_path):
    file_path = tmp_path / "voice.ogg"
    file_path.write_bytes(b"audio")
    state = UserLanguageState()
    state.set_mode(user_id=123, mode=LanguageMode.CANTONESE)
    downloader = FakeDownloader(file_path)
    transcriber = FakeTranscriber("hello transcript")
    app = SpeechToTextBotApp(
        language_state=state,
        downloader=downloader,
        transcriber=transcriber,
    )

    result = await app.transcribe_audio(user_id=123, file_id="telegram-file-id")

    assert result == "hello transcript"
    assert downloader.downloaded_file_ids == ["telegram-file-id"]
    assert transcriber.calls == [(file_path, LanguageMode.CANTONESE)]
    assert not file_path.exists()


@pytest.mark.asyncio
async def test_transcribe_audio_reports_empty_transcript(tmp_path):
    file_path = tmp_path / "voice.ogg"
    file_path.write_bytes(b"audio")
    app = SpeechToTextBotApp(
        language_state=UserLanguageState(),
        downloader=FakeDownloader(file_path),
        transcriber=FakeTranscriber("   "),
    )

    result = await app.transcribe_audio(user_id=123, file_id="telegram-file-id")

    assert result == "No clear speech was detected."

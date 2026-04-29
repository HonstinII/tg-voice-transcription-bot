from pathlib import Path
from typing import Protocol

from app.bot.state import UserLanguageState
from app.services.language_hint import LanguageMode


class AudioDownloader(Protocol):
    async def download(self, file_id: str) -> Path:
        ...


class AudioTranscriber(Protocol):
    async def transcribe(self, file_path: Path, mode: LanguageMode) -> str:
        ...


class SpeechToTextBotApp:
    def __init__(
        self,
        language_state: UserLanguageState,
        downloader: AudioDownloader,
        transcriber: AudioTranscriber,
    ) -> None:
        self._language_state = language_state
        self._downloader = downloader
        self._transcriber = transcriber

    async def transcribe_audio(self, user_id: int, file_id: str) -> str:
        file_path = await self._downloader.download(file_id)
        try:
            mode = self._language_state.get_mode(user_id)
            transcript = (await self._transcriber.transcribe(file_path, mode)).strip()
            if not transcript:
                return "No clear speech was detected."
            return transcript
        finally:
            file_path.unlink(missing_ok=True)

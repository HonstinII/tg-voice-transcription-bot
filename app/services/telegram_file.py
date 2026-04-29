from pathlib import Path
from tempfile import NamedTemporaryFile

from aiogram import Bot


class FileTooLargeError(Exception):
    pass


class TelegramFileDownloader:
    def __init__(self, bot: Bot, max_file_size_mb: int) -> None:
        self._bot = bot
        self._max_file_size_bytes = max_file_size_mb * 1024 * 1024

    async def download(self, file_id: str) -> Path:
        telegram_file = await self._bot.get_file(file_id)
        file_size = telegram_file.file_size or 0
        if file_size > self._max_file_size_bytes:
            raise FileTooLargeError("telegram file is too large")

        suffix = Path(telegram_file.file_path or "").suffix or ".ogg"
        with NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_path = Path(temp_file.name)

        await self._bot.download_file(telegram_file.file_path, destination=temp_path)
        return temp_path

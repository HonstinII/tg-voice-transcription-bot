from pathlib import Path

import pytest

from app.services.telegram_file import FileTooLargeError, TelegramFileDownloader


class FakeTelegramFile:
    def __init__(self, file_path: str, file_size: int) -> None:
        self.file_path = file_path
        self.file_size = file_size


class FakeBot:
    def __init__(self, file_path: str = "voice/file.oga", file_size: int = 1024) -> None:
        self.file = FakeTelegramFile(file_path=file_path, file_size=file_size)
        self.download_destination = None

    async def get_file(self, file_id: str) -> FakeTelegramFile:
        return self.file

    async def download_file(self, file_path: str, destination: Path) -> None:
        self.download_destination = destination
        destination.write_bytes(b"audio")


@pytest.mark.asyncio
async def test_telegram_file_downloader_preserves_extension():
    bot = FakeBot(file_path="music/sample.m4a")
    downloader = TelegramFileDownloader(bot=bot, max_file_size_mb=20)

    path = await downloader.download("file-id")

    try:
        assert path.suffix == ".m4a"
        assert path.read_bytes() == b"audio"
    finally:
        path.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_telegram_file_downloader_rejects_large_files():
    bot = FakeBot(file_size=21 * 1024 * 1024)
    downloader = TelegramFileDownloader(bot=bot, max_file_size_mb=20)

    with pytest.raises(FileTooLargeError):
        await downloader.download("file-id")

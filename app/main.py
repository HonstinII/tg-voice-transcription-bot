import asyncio
import logging

from aiogram import Bot, Dispatcher, Router

from app.bot.audio_app import SpeechToTextBotApp
from app.bot.handlers import register_handlers
from app.bot.state import UserLanguageState
from app.config import Settings
from app.services.telegram_file import TelegramFileDownloader
from app.services.volc_asr import VolcAsrConfig, VolcAsrTranscriptionService


async def run() -> None:
    settings = Settings()
    logging.basicConfig(level=logging.INFO)

    bot = Bot(token=settings.telegram_bot_token)
    dispatcher = Dispatcher()
    router = Router()
    language_state = UserLanguageState()
    speech_to_text_app = SpeechToTextBotApp(
        language_state=language_state,
        downloader=TelegramFileDownloader(bot, max_file_size_mb=settings.max_file_size_mb),
        transcriber=VolcAsrTranscriptionService(
            config=VolcAsrConfig(
                app_id=settings.volc_app_id,
                access_token=settings.volc_access_token,
                resource_id=settings.volc_asr_resource_id,
                url=settings.volc_asr_url,
            ),
        ),
    )
    register_handlers(router, language_state, speech_to_text_app)
    dispatcher.include_router(router)

    await dispatcher.start_polling(bot)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

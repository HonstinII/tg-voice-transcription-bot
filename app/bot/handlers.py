from typing import Optional

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from app.bot.audio_app import SpeechToTextBotApp
from app.bot.responses import (
    language_mode_reply,
    start_reply,
    unsupported_message_reply,
)
from app.bot.state import UserLanguageState
from app.services.language_hint import LanguageMode
from app.services.telegram_file import FileTooLargeError
from app.utils.text_splitter import split_text


def register_handlers(
    router: Router,
    language_state: UserLanguageState,
    speech_to_text_app: SpeechToTextBotApp,
) -> None:
    @router.message(Command("start"))
    async def handle_start(message: Message) -> None:
        if message.from_user is None:
            await message.answer(unsupported_message_reply())
            return

        mode = language_state.get_mode(message.from_user.id)
        await message.answer(start_reply(mode))

    @router.message(Command("auto"))
    async def handle_auto(message: Message) -> None:
        await _set_mode(message, language_state, LanguageMode.AUTO)

    @router.message(Command("en"))
    async def handle_en(message: Message) -> None:
        await _set_mode(message, language_state, LanguageMode.ENGLISH)

    @router.message(Command("zh"))
    async def handle_zh(message: Message) -> None:
        await _set_mode(message, language_state, LanguageMode.MANDARIN)

    @router.message(Command("yue"))
    async def handle_yue(message: Message) -> None:
        await _set_mode(message, language_state, LanguageMode.CANTONESE)

    @router.message(F.voice | F.audio)
    async def handle_audio(message: Message) -> None:
        if message.from_user is None:
            await message.answer(unsupported_message_reply())
            return

        file_id = _audio_file_id(message)
        if file_id is None:
            await message.answer(unsupported_message_reply())
            return

        status_msg = await message.reply("🎙️ Transcribing...")
        try:
            transcript = await speech_to_text_app.transcribe_audio(
                user_id=message.from_user.id,
                file_id=file_id,
            )
        except FileTooLargeError:
            await status_msg.edit_text("❌ File is too large. Please send a shorter clip or split the audio.")
            return
        except Exception:
            await status_msg.edit_text("❌ Transcription failed. Please retry or switch language mode.")
            return

        await status_msg.delete()
        for chunk in split_text(transcript):
            await message.reply(f"📝 {chunk}")

    @router.message()
    async def handle_unsupported(message: Message) -> None:
        await message.answer(unsupported_message_reply())


async def _set_mode(
    message: Message,
    language_state: UserLanguageState,
    mode: LanguageMode,
) -> None:
    if message.from_user is None:
        await message.answer(unsupported_message_reply())
        return

    language_state.set_mode(message.from_user.id, mode)
    await message.answer(language_mode_reply(mode))


def _audio_file_id(message: Message) -> Optional[str]:
    if message.voice is not None:
        return message.voice.file_id
    if message.audio is not None:
        return message.audio.file_id
    return None

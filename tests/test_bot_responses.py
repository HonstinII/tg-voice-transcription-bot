from app.bot.responses import language_mode_reply, start_reply, unsupported_message_reply, voice_received_reply
from app.services.language_hint import LanguageMode


def test_start_reply_shows_current_mode_and_commands():
    reply = start_reply(LanguageMode.AUTO)

    assert "Current mode: auto" in reply
    assert "/yue" in reply


def test_language_mode_reply_confirms_new_mode():
    reply = language_mode_reply(LanguageMode.CANTONESE)

    assert reply == "Language mode set to yue."


def test_voice_received_reply_mentions_next_transcription_step():
    reply = voice_received_reply(LanguageMode.ENGLISH)

    assert "Received your audio" in reply
    assert "mode: en" in reply


def test_unsupported_message_reply_asks_for_voice_or_audio():
    assert unsupported_message_reply() == "Please send a voice or audio message."

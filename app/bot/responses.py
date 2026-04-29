from app.services.language_hint import LanguageMode


def start_reply(mode: LanguageMode) -> str:
    return (
        "Send me a voice or audio message and I will transcribe it.\n\n"
        f"Current mode: {mode.value}\n"
        "Commands: /auto, /en, /zh, /yue"
    )


def language_mode_reply(mode: LanguageMode) -> str:
    return f"Language mode set to {mode.value}."


def voice_received_reply(mode: LanguageMode) -> str:
    return (
        "Received your audio. Transcription wiring comes next.\n"
        f"Current mode: {mode.value}"
    )


def unsupported_message_reply() -> str:
    return "Please send a voice or audio message."

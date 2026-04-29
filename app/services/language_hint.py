from enum import Enum
from typing import Optional


class LanguageMode(str, Enum):
    AUTO = "auto"
    ENGLISH = "en"
    MANDARIN = "zh"
    CANTONESE = "yue"


_COMMAND_ALIASES = {
    "/auto": LanguageMode.AUTO,
    "auto": LanguageMode.AUTO,
    "/en": LanguageMode.ENGLISH,
    "en": LanguageMode.ENGLISH,
    "/zh": LanguageMode.MANDARIN,
    "zh": LanguageMode.MANDARIN,
    "/yue": LanguageMode.CANTONESE,
    "yue": LanguageMode.CANTONESE,
}

_LANGUAGE_INSTRUCTIONS = {
    LanguageMode.ENGLISH: "English",
    LanguageMode.MANDARIN: "Chinese",
    LanguageMode.CANTONESE: "Cantonese",
}


def parse_language_mode(value: str) -> LanguageMode:
    normalized = value.strip().lower()
    try:
        return _COMMAND_ALIASES[normalized]
    except KeyError as exc:
        raise ValueError(f"unsupported language mode: {value}") from exc


def language_instruction(mode: LanguageMode) -> Optional[str]:
    return _LANGUAGE_INSTRUCTIONS.get(mode)

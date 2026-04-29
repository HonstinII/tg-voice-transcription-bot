import pytest

from app.services.language_hint import LanguageMode, language_instruction, parse_language_mode


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("/auto", LanguageMode.AUTO),
        ("/en", LanguageMode.ENGLISH),
        ("/zh", LanguageMode.MANDARIN),
        ("/yue", LanguageMode.CANTONESE),
        ("/EN", LanguageMode.ENGLISH),
        (" yue ", LanguageMode.CANTONESE),
    ],
)
def test_parse_language_mode_accepts_commands_and_plain_values(command, expected):
    assert parse_language_mode(command) == expected


def test_parse_language_mode_rejects_unknown_values():
    with pytest.raises(ValueError):
        parse_language_mode("/fr")


def test_language_instruction_returns_none_for_auto():
    assert language_instruction(LanguageMode.AUTO) is None


def test_language_instruction_gives_cantonese_hint():
    assert language_instruction(LanguageMode.CANTONESE) == "Cantonese"

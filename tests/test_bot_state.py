from app.bot.state import UserLanguageState
from app.services.language_hint import LanguageMode


def test_user_language_state_defaults_to_auto():
    state = UserLanguageState()

    assert state.get_mode(user_id=123) == LanguageMode.AUTO


def test_user_language_state_remembers_mode_per_user():
    state = UserLanguageState()

    state.set_mode(user_id=123, mode=LanguageMode.CANTONESE)

    assert state.get_mode(user_id=123) == LanguageMode.CANTONESE
    assert state.get_mode(user_id=456) == LanguageMode.AUTO

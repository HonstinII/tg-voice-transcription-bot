from app.services.language_hint import LanguageMode


class UserLanguageState:
    """In-memory language preference store for the personal bot."""

    def __init__(self) -> None:
        self._modes: dict[int, LanguageMode] = {}

    def get_mode(self, user_id: int) -> LanguageMode:
        return self._modes.get(user_id, LanguageMode.AUTO)

    def set_mode(self, user_id: int, mode: LanguageMode) -> None:
        self._modes[user_id] = mode

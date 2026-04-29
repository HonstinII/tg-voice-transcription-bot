import pytest

from app.config import Settings


def test_settings_loads_required_values():
    settings = Settings(
        _env_file=None,
        telegram_bot_token="telegram-token",
        openai_api_key="openai-key",
    )

    assert settings.telegram_bot_token == "telegram-token"
    assert settings.openai_api_key == "openai-key"
    assert settings.max_file_size_mb == 20
    assert settings.openai_base_url is None
    assert settings.openai_transcribe_model == "gpt-4o-mini-transcribe"
    assert settings.volc_asr_url == "wss://openspeech.bytedance.com/api/v3/sauc/bigmodel_async"
    assert settings.volc_asr_resource_id == "volc.seedasr.sauc.duration"


def test_settings_loads_optional_openai_proxy_values():
    settings = Settings(
        _env_file=None,
        telegram_bot_token="telegram-token",
        openai_api_key="openai-key",
        openai_base_url="https://api.example.com/v1",
        openai_transcribe_model="custom-transcribe-model",
    )

    assert str(settings.openai_base_url) == "https://api.example.com/v1"
    assert settings.openai_transcribe_model == "custom-transcribe-model"


def test_settings_treats_blank_openai_base_url_as_none():
    settings = Settings(
        _env_file=None,
        telegram_bot_token="telegram-token",
        openai_api_key="openai-key",
        openai_base_url="",
    )

    assert settings.openai_base_url is None


def test_settings_rejects_empty_required_values():
    with pytest.raises(ValueError):
        Settings(_env_file=None, telegram_bot_token="", openai_api_key="openai-key")

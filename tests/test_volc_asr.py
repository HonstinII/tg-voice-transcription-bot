import gzip
import json

import pytest

from app.services.language_hint import LanguageMode
from app.services.volc_asr import (
    VolcAsrConfig,
    VolcAsrProtocolError,
    audio_format_for_path,
    build_audio_request,
    build_full_client_request,
    extract_transcript,
    parse_server_response,
)


def test_audio_format_for_telegram_voice_uses_ogg_opus():
    assert audio_format_for_path("voice.oga") == ("ogg", "opus")


def test_audio_format_for_mp3_uses_raw_codec():
    assert audio_format_for_path("clip.mp3") == ("mp3", "raw")


def test_audio_format_rejects_unsupported_container():
    with pytest.raises(ValueError):
        audio_format_for_path("clip.m4a")


def test_build_full_client_request_uses_gzip_json_payload():
    payload = {"audio": {"format": "ogg", "codec": "opus"}, "request": {"model_name": "bigmodel"}}

    frame = build_full_client_request(payload)

    assert frame[:4] == bytes([0x11, 0x10, 0x11, 0x00])
    payload_size = int.from_bytes(frame[4:8], "big")
    decoded = json.loads(gzip.decompress(frame[8 : 8 + payload_size]))
    assert decoded == payload


def test_build_audio_request_marks_final_packet():
    frame = build_audio_request(b"audio", is_final=True)

    assert frame[:4] == bytes([0x11, 0x22, 0x01, 0x00])
    assert gzip.decompress(frame[8:]) == b"audio"


def test_parse_server_response_extracts_json_payload():
    payload = gzip.compress(json.dumps({"result": {"text": "hello"}}).encode("utf-8"))
    frame = bytes([0x11, 0x90, 0x11, 0x00]) + len(payload).to_bytes(4, "big") + payload

    assert parse_server_response(frame) == {"result": {"text": "hello"}}


def test_parse_server_response_marks_final_response():
    payload = gzip.compress(json.dumps({"result": {"text": "done"}}).encode("utf-8"))
    frame = (
        bytes([0x11, 0x93, 0x11, 0x00])
        + (3).to_bytes(4, "big")
        + len(payload).to_bytes(4, "big")
        + payload
    )

    assert parse_server_response(frame) == {"result": {"text": "done"}, "_is_final": True}


def test_parse_server_response_raises_for_error_frame():
    payload = b'{"error":"bad request"}'
    frame = bytes([0x11, 0xF0, 0x10, 0x00]) + (45000001).to_bytes(4, "big") + len(payload).to_bytes(4, "big") + payload

    with pytest.raises(VolcAsrProtocolError, match="45000001"):
        parse_server_response(frame)


def test_extract_transcript_reads_result_text():
    assert extract_transcript({"result": {"text": " hello "}}) == "hello"


def test_volc_asr_config_builds_headers():
    config = VolcAsrConfig(
        app_id="app",
        access_token="token",
        resource_id="volc.seedasr.sauc.duration",
    )

    headers = config.headers("request-id")

    assert headers["X-Api-App-Key"] == "app"
    assert headers["X-Api-Access-Key"] == "token"
    assert headers["X-Api-Resource-Id"] == "volc.seedasr.sauc.duration"
    assert headers["X-Api-Request-Id"] == "request-id"
    assert headers["X-Api-Sequence"] == "-1"

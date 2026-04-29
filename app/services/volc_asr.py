import gzip
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import websockets

from app.services.language_hint import LanguageMode


class VolcAsrProtocolError(Exception):
    pass


@dataclass(frozen=True)
class VolcAsrConfig:
    app_id: str
    access_token: str
    resource_id: str
    url: str = "wss://openspeech.bytedance.com/api/v3/sauc/bigmodel_async"

    def headers(self, request_id: str) -> dict[str, str]:
        return {
            "X-Api-App-Key": self.app_id,
            "X-Api-Access-Key": self.access_token,
            "X-Api-Resource-Id": self.resource_id,
            "X-Api-Request-Id": request_id,
            "X-Api-Sequence": "-1",
        }


class VolcAsrTranscriptionService:
    def __init__(self, config: VolcAsrConfig, chunk_size: int = 32 * 1024) -> None:
        self._config = config
        self._chunk_size = chunk_size

    async def transcribe(self, file_path: Path, mode: LanguageMode) -> str:
        request_id = str(uuid.uuid4())
        headers = self._config.headers(request_id)
        audio_format, codec = audio_format_for_path(file_path.name)
        init_payload = build_init_payload(
            audio_format=audio_format,
            codec=codec,
            mode=mode,
        )
        latest_text = ""

        async with websockets.connect(self._config.url, extra_headers=headers) as websocket:
            await websocket.send(build_full_client_request(init_payload))
            first_response = parse_server_response(await websocket.recv())
            latest_text = extract_transcript(first_response) or latest_text

            chunks = _read_chunks(file_path, self._chunk_size)
            if not chunks:
                chunks = [b""]

            for index, chunk in enumerate(chunks):
                is_final = index == len(chunks) - 1
                await websocket.send(build_audio_request(chunk, is_final=is_final))
                while True:
                    response = parse_server_response(await websocket.recv())
                    latest_text = extract_transcript(response) or latest_text
                    if response.get("_is_final") or not is_final:
                        break

        return latest_text.strip()


def audio_format_for_path(path: str) -> tuple[str, str]:
    suffix = Path(path).suffix.lower()
    if suffix in {".ogg", ".oga"}:
        return "ogg", "opus"
    if suffix == ".mp3":
        return "mp3", "raw"
    if suffix == ".wav":
        return "wav", "raw"
    if suffix == ".pcm":
        return "pcm", "raw"
    raise ValueError(f"unsupported audio container for Volc ASR: {suffix or path}")


def build_init_payload(audio_format: str, codec: str, mode: LanguageMode) -> dict[str, Any]:
    audio: dict[str, Any] = {
        "format": audio_format,
        "codec": codec,
        "rate": 16000,
        "bits": 16,
        "channel": 1,
    }
    language = volc_language_for_mode(mode)
    if language:
        audio["language"] = language

    return {
        "user": {"uid": "telegram-user"},
        "audio": audio,
        "request": {
            "model_name": "bigmodel",
            "enable_itn": True,
            "enable_punc": True,
            "enable_nonstream": True,
            "enable_lid": mode == LanguageMode.AUTO,
            "result_type": "full",
        },
    }


def volc_language_for_mode(mode: LanguageMode) -> Optional[str]:
    if mode == LanguageMode.ENGLISH:
        return "en-US"
    if mode == LanguageMode.MANDARIN:
        return "zh-CN"
    if mode == LanguageMode.CANTONESE:
        return "yue-CN"
    return None


def build_full_client_request(payload: dict[str, Any]) -> bytes:
    body = gzip.compress(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    return bytes([0x11, 0x10, 0x11, 0x00]) + len(body).to_bytes(4, "big") + body


def build_audio_request(payload: bytes, is_final: bool) -> bytes:
    body = gzip.compress(payload)
    flags = 0x02 if is_final else 0x00
    return bytes([0x11, 0x20 | flags, 0x01, 0x00]) + len(body).to_bytes(4, "big") + body


def parse_server_response(frame: bytes) -> dict[str, Any]:
    if len(frame) < 8:
        raise VolcAsrProtocolError("server response frame is too short")

    header_size = (frame[0] & 0x0F) * 4
    message_type = frame[1] >> 4
    flags = frame[1] & 0x0F
    compression = frame[2] & 0x0F
    offset = header_size

    if message_type == 0x0F:
        if len(frame) < offset + 8:
            raise VolcAsrProtocolError("server error frame is too short")
        error_code = int.from_bytes(frame[offset : offset + 4], "big")
        payload_size = int.from_bytes(frame[offset + 4 : offset + 8], "big")
        payload = frame[offset + 8 : offset + 8 + payload_size]
        if compression == 0x01:
            payload = gzip.decompress(payload)
        message = payload.decode("utf-8", errors="replace")
        raise VolcAsrProtocolError(f"{error_code}: {message}")

    if flags in {0x01, 0x03}:
        offset += 4

    if len(frame) < offset + 4:
        raise VolcAsrProtocolError("server response frame has no payload size")

    payload_size = int.from_bytes(frame[offset : offset + 4], "big")
    payload = frame[offset + 4 : offset + 4 + payload_size]
    if compression == 0x01:
        payload = gzip.decompress(payload)

    if message_type != 0x09:
        raise VolcAsrProtocolError(f"unexpected server message type: {message_type}")

    response = json.loads(payload.decode("utf-8"))
    if flags == 0x03:
        response["_is_final"] = True
    return response


def extract_transcript(response: dict[str, Any]) -> str:
    result = response.get("result") or {}
    text = result.get("text") or ""
    return text.strip()


def _read_chunks(file_path: Path, chunk_size: int) -> list[bytes]:
    chunks: list[bytes] = []
    with file_path.open("rb") as audio_file:
        while True:
            chunk = audio_file.read(chunk_size)
            if not chunk:
                break
            chunks.append(chunk)
    return chunks

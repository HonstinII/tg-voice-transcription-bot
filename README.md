# Telegram Personal Speech-to-Text Bot

Personal Telegram bot for turning voice and audio messages into text.

## Current Status

This repository currently contains the first implementation step:

- Python package scaffold
- Runtime settings loader
- Language mode helpers for `auto`, `en`, `zh`, and `yue`
- Telegram-safe text splitting helper
- Telegram bot command handlers and polling entrypoint
- Telegram media download and Volcengine Doubao ASR transcription services
- Unit tests for the small foundation pieces

Manual Telegram testing comes next.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then edit `.env` with your Telegram bot token and OpenAI API key.
For the current default ASR backend, also set the Volcengine APP ID, Access Token, Secret Key, ASR URL, and resource ID.

## Test

```bash
pytest -q
```

## Run

```bash
python -m app.main
```

Current bot behavior:

- `/start` shows the active language mode and available commands.
- `/auto`, `/en`, `/zh`, and `/yue` update the in-memory language mode.
- Voice and audio messages are downloaded, transcribed, and returned as text.
- Oversized files are rejected before transcription.

## Design

See [docs/superpowers/specs/2026-04-29-tg-stt-bot-design.md](docs/superpowers/specs/2026-04-29-tg-stt-bot-design.md).

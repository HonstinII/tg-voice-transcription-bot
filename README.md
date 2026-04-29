# Telegram Personal Speech-to-Text Bot

[![中文](https://img.shields.io/badge/README-中文-red.svg)](README.zh.md)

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

## Features

- 🎙️ Transcribe voice messages and audio files
- 🌐 Multi-language support: Auto-detect, English, Mandarin, Cantonese
- 💬 **Reply to original voice message** with transcription for clarity
- 📁 Supports multiple audio formats: OGG, MP3, WAV, PCM
- ⚡ Fast and accurate speech recognition using Volcengine ASR
- 🧪 Comprehensive unit test coverage

## Quick Start

### Requirements

- Python 3.8+
- Telegram Bot Token (get from [@BotFather](https://t.me/botfather))
- Volcengine ASR account (or OpenAI API Key)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/HonstinII/tg-voice-transcription-bot.git
cd tg-voice-transcription-bot

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
```

### Configuration

Edit `.env` file with your credentials:

```env
# Telegram Bot Token (from @BotFather)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# OpenAI API Key (optional, as fallback)
OPENAI_API_KEY=your_openai_api_key

# Volcengine ASR Configuration (primary)
VOLC_APP_ID=your_volc_app_id
VOLC_ACCESS_TOKEN=your_volc_access_token
VOLC_SECRET_KEY=your_volc_secret_key

# File size limit (MB)
MAX_FILE_SIZE_MB=20
```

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

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Show active language mode and available commands |
| `/auto` | Automatic language detection mode |
| `/en` | English priority mode |
| `/zh` | Mandarin priority mode |
| `/yue` | Cantonese priority mode |

## Project Structure

```
tg-voice-transcription-bot/
├── app/
│   ├── bot/              # Telegram bot logic
│   │   ├── audio_app.py  # Core business logic
│   │   ├── handlers.py   # Message handlers
│   │   ├── responses.py  # Response templates
│   │   └── state.py      # User language state
│   ├── services/         # Service layer
│   │   ├── volc_asr.py   # Volcengine ASR
│   │   ├── telegram_file.py  # File download service
│   │   └── language_hint.py  # Language modes
│   ├── utils/            # Utilities
│   └── config.py         # Configuration management
├── tests/                # Unit tests
├── docs/                 # Design documents
├── requirements.txt      # Dependencies
└── README.md             # Project documentation
```

## Tech Stack

- **Bot Framework**: [aiogram](https://docs.aiogram.dev/) 3.x
- **ASR Service**: Volcengine Speech Recognition
- **Configuration**: Pydantic Settings
- **Testing**: pytest + pytest-asyncio

## Design

See [docs/superpowers/specs/2026-04-29-tg-stt-bot-design.md](docs/superpowers/specs/2026-04-29-tg-stt-bot-design.md).

## Notes

- ⚠️ `.env` file contains sensitive information, **DO NOT commit to Git**
- 🔄 Language mode is stored in memory only, resets to `auto` on restart
- 📦 Designed for personal use, multi-user persistence not supported yet

## License

MIT License

# Telegram Personal Speech-to-Text Bot Design

## Goal

Build a personal-use Telegram bot that converts incoming voice and audio messages into text and replies with the transcript. The first version is optimized for fastest path to a usable deployment, not lowest long-term cost or multi-user scalability.

## User

Single private user in a direct Telegram chat with the bot.

## Success Criteria

- The bot accepts Telegram `voice` and `audio` messages in a private chat.
- The bot downloads the media file and transcribes it into text.
- The bot replies with the transcript in the same chat.
- The bot supports English, Mandarin Chinese, and Cantonese-oriented usage.
- The bot can be started locally with minimal setup.

## Non-Goals

- Multi-user support
- Group chat support
- Web dashboard
- Persistent history
- Billing, quotas, or authentication
- Summarization, translation, or speaker diarization
- Self-hosted ASR models in v1

## Recommended Architecture

### Stack

- Python
- `aiogram` for Telegram bot handling
- OpenAI speech-to-text API for transcription
- Local `.env` configuration
- Long polling for the initial runtime mode

### Components

1. `Telegram handlers`
   - Handle `/start`, `/auto`, `/en`, `/zh`, `/yue`
   - Accept `voice` and `audio` messages
   - Send transcript or error replies

2. `Telegram file service`
   - Resolve Telegram file metadata
   - Download file bytes to a temporary local path

3. `Transcription service`
   - Accept local file path plus language mode
   - Call the transcription API
   - Return normalized transcript text

4. `Configuration`
   - Load `TELEGRAM_BOT_TOKEN`
   - Load `OPENAI_API_KEY`
   - Optional limits such as max accepted file size

## Language Strategy

Default mode is `auto`.

Manual override commands:

- `/auto` for automatic language handling
- `/en` for English priority
- `/zh` for Mandarin priority
- `/yue` for Cantonese priority

Rationale:

- English and Mandarin are expected to perform well in the initial setup.
- Cantonese is likely workable but should not rely on automatic detection alone.
- Manual language hints provide a lightweight reliability boost without adding significant complexity.

The selected mode is stored only in memory for v1. Restarting the bot resets the mode to `auto`, which is acceptable for a personal-use bot.

## Message Flow

1. User sends a `voice` or `audio` message to the bot.
2. Bot checks that the chat is private and the media type is supported.
3. Bot downloads the media file from Telegram.
4. Bot validates size and basic format compatibility.
5. Bot passes the file and active language mode to the transcription service.
6. Transcription service calls the ASR API and receives transcript text.
7. Bot replies with the transcript.

## Error Handling

- Unsupported message type: ask the user to send voice or audio.
- File too large: ask the user to send a shorter clip or split the audio.
- Download failure: ask the user to retry.
- Transcription failure: ask the user to retry or switch language mode.
- Empty transcript: tell the user no clear speech was detected.

Error messages should be short and user-readable. Internal exception details should stay in logs only.

## Operational Constraints

- Initial runtime uses polling, not webhook.
- No database is required.
- Temporary files should be deleted after processing when possible.
- Logging should be sufficient for local debugging.

## Testing Strategy

### Manual acceptance test

- Send an English voice message and verify transcript quality.
- Send a Mandarin voice message and verify transcript quality.
- Send a Cantonese voice message and verify basic usability.
- Switch language modes with commands and verify behavior remains stable.
- Send an unsupported or oversized file and verify the error message.

### Minimal automated tests

- Unit test language mode resolution.
- Unit test transcript reply text splitting if needed.
- Unit test configuration loading and validation.

## Future Expansion

Potential next steps after v1:

- Save preferred language mode persistently
- Add summary and translation commands
- Add deployment packaging with Docker
- Add webhook mode for hosted deployment
- Add access restriction to a specific Telegram user ID

## OpenAI/Telegram Assumptions

- Telegram bot file download support is sufficient for the target personal workflow.
- OpenAI speech-to-text API is used as the initial transcription backend.
- Real-world Cantonese quality must be validated with actual user samples before stronger product claims are made.

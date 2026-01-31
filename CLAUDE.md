# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a WhatsApp chatbot service that receives webhook messages from WhatsApp, processes them through an AI service (Chatbase), and manages user contacts in Google Sheets. The bot supports auto-reply toggling per user and handles various message types (text, images, audio, video, documents, location).

## Development Commands

### Local Development
```bash
# Install dependencies (Python 3.12)
pip install -r requirements.txt

# Run with hot reload (recommended for development)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Simple run without reload
python main.py
```

### Docker
```bash
# Build and run with Docker Compose
docker-compose up --build

# Run in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop containers
docker-compose down
```

Note: API runs on port 8000 locally, exposed as 11680 in Docker.

## Architecture

### Request Flow
1. **Webhook Reception** (`routes.py`): FastAPI endpoints receive WhatsApp webhooks (GET for verification, POST for messages)
2. **Message Parsing** (`parsers.py`): `WhatsAppMessageParser` extracts user info and message content from webhook payload
3. **Message Handling** (`handlers.py`): `MessageHandler` orchestrates the processing pipeline:
   - Logs message details
   - Checks/creates user in Google Sheets
   - Verifies auto-reply flag
   - Gets AI response from Chatbase
   - Sends reply via WhatsApp API
   - Disables auto-reply if AI requests human agent
4. **Services Layer** (`services.py`): Three main services with abstract interfaces:
   - `ChatbaseService` (AIService): Manages AI conversation with Chatbase API
   - `WhatsAppService` (MessagingService): Handles WhatsApp API interactions
   - `GoogleSheetService`: Manages user contacts (wa_id, username, auto_reply flag)

### Module Responsibilities
- **main.py**: FastAPI app initialization and router inclusion
- **routes.py**: Webhook endpoints and service wiring
- **models.py**: `UserMessage` dataclass with conversation_id property
- **parsers.py**: WhatsApp payload parsing logic
- **handlers.py**: Message processing orchestration
- **services.py**: External service integrations (AI, WhatsApp, Google Sheets)
- **config.py**: Environment-based configuration using dataclasses

### Key Design Patterns
- **Abstract interfaces**: `AIService` and `MessagingService` allow service swapping
- **Async processing**: Messages handled via `asyncio.create_task()` to avoid blocking webhook responses
- **Lazy loading**: Google Sheets connection initialized on first use
- **Conversation tracking**: Uses first 8 chars of wa_id for Chatbase conversation_id

### Google Sheets Integration
The bot maintains a contacts sheet with columns: `wa_id | username | auto_reply`
- New users automatically get `auto_reply=true`
- If AI response contains "真人客服將會儘速回覆您", auto_reply is set to false
- Messages to users with `auto_reply=false` are skipped

## Configuration

Required environment variables (set in `.env` or docker-compose.yml):
```
WHATSAPP_VERIFY_TOKEN
WHATSAPP_ACCESS_TOKEN
WHATSAPP_PHONE_NUMBER_ID
CHATBASE_TOKEN
CHATBASE_CHATBOT_ID
GOOGLE_SPREADSHEET_ID
GOOGLE_SHEET_NAME
```

Required file: `credentials.json` (Google service account credentials)

## Code Style

- Follow PEP 8 with 4-space indentation
- Use modern type hints (`str | None` instead of `Optional[str]`)
- Keep functions focused and single-purpose
- Use descriptive names for services (e.g., `ChatbaseService`, `WhatsAppService`)
- Logging via `print()` statements (consider structured logging for production)

## Testing

No automated tests currently exist. If adding tests:
- Use `pytest` framework
- Name test files `test_*.py`
- Mock external HTTP calls (WhatsApp, Chatbase) and Google Sheets
- Focus on: parsers, services, webhook flow
- Run with: `pytest` from repo root

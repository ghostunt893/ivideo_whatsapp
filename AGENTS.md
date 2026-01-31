# Repository Guidelines

## Project Structure & Module Organization
- `main.py` starts the FastAPI app; `routes.py` wires webhook endpoints; `handlers.py`, `services.py`, `parsers.py`, and `models.py` contain message parsing, AI/WhatsApp/Sheets services, and data models.
- `config.py` builds runtime configs from environment variables. Keep secrets in env files, not in source.
- `docker-compose.yml` and `Dockerfile` provide containerized runs; `requirements.txt` pins Python dependencies. No tests directory yet.

## Build, Test, and Development Commands
- Install deps locally: `pip install -r requirements.txt` (Python 3.12).
- Run with live reload in dev: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`.
- Simple run without reload: `python main.py`.
- Containerized: `docker-compose up --build` (exposes API on `11680:8000`).

## Coding Style & Naming Conventions
- Follow PEP 8 with 4-space indentation; keep functions short and single-purpose.
- Use type hints (`str | None`) consistently, mirroring existing code.
- Prefer descriptive names for handlers/services (e.g., `ChatbaseService`, `WhatsAppService`); keep module-level constants uppercase.
- Logging: match current lightweight `print` debug output; add structured logging if complexity grows.

## Testing Guidelines
- No automated tests are present. If adding tests, prefer `pytest`, name files `test_*.py`, and aim for coverage on parsers, services, and webhook flows.
- Run tests with `pytest` from repo root; include fixtures/mocks for external HTTP and Google Sheets calls.

## Configuration & Security
- Required env vars: `WHATSAPP_VERIFY_TOKEN`, `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `CHATBASE_TOKEN`, `CHATBASE_CHATBOT_ID`, `GOOGLE_SPREADSHEET_ID`, `GOOGLE_SHEET_NAME`, plus `credentials.json` for Google auth.
- Use a local `.env` or Compose overrides; never commit real tokens. Rotate secrets if they are exposed in logs or config examples.

## Commit & Pull Request Guidelines
- Use clear, imperative commit subjects (e.g., `Add webhook verification guard`); keep body lines under 72 chars and explain why, not just what.
- For PRs, include summary, test results, affected endpoints, and config changes. Link related issues/tasks and add screenshots for API responses/log samples when helpful.

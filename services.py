from __future__ import annotations

from abc import ABC, abstractmethod

import gspread
import httpx
from google.oauth2.service_account import Credentials

from config import ChatbaseConfig, GoogleSheetConfig, WhatsAppConfig


# =============================================================================
# AI Service Interface
# =============================================================================
class AIService(ABC):
    """Abstract interface for AI chat services."""

    @abstractmethod
    async def get_response(self, message: str, conversation_id: str) -> str | None:
        pass


# =============================================================================
# Chatbase AI Service
# =============================================================================
class ChatbaseService(AIService):
    """Chatbase AI service implementation."""

    API_URL = "https://www.chatbase.co/api/v1/chat"

    def __init__(self, config: ChatbaseConfig):
        self.config = config

    async def get_response(self, message: str, conversation_id: str) -> str | None:
        print(f"Chatbase config: {self.config.token}")
        headers = {
            "Authorization": f"Bearer {self.config.token}",
            "Content-Type": "application/json",
        }
        payload = {
            "chatbotId": self.config.chatbot_id,
            "messages": [{"role": "user", "content": message}],
            "conversationId": conversation_id,
            "model": self.config.model,
            "temperature": self.config.temperature,
            "stream": self.config.stream,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(self.API_URL, headers=headers, json=payload)
            print(f"Chatbase API response: {response.status_code}")
            print(response.text)

            if response.status_code == 200:
                data = response.json()
                ai_reply = data.get("text", "")
                print(f"AI Reply: {ai_reply}")
                return ai_reply
        return None


# =============================================================================
# Messaging Service Interface
# =============================================================================
class MessagingService(ABC):
    """Abstract interface for messaging services."""

    @abstractmethod
    async def send_text(self, to: str, message: str) -> bool:
        pass


# =============================================================================
# WhatsApp Messaging Service
# =============================================================================
class WhatsAppService(MessagingService):
    """WhatsApp messaging service implementation."""

    def __init__(self, config: WhatsAppConfig):
        self.config = config

    async def send_text(self, to: str, message: str) -> bool:
        url = f"{self.config.api_base_url}/{self.config.phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": message},
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload)
            print(f"WhatsApp API response: {response.status_code}")
            print(response.text)
            return response.status_code == 200

    def verify_webhook(self, mode: str, token: str, challenge: str) -> str | None:
        """Verify webhook subscription. Returns challenge if valid, None otherwise."""
        if mode == "subscribe" and token == self.config.verify_token:
            print("WEBHOOK VERIFIED")
            return challenge
        return None


# =============================================================================
# Google Sheet Service
# =============================================================================
class GoogleSheetService:
    """Google Sheets service for managing contacts."""

    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]

    def __init__(self, config: GoogleSheetConfig):
        self.config = config
        self._sheet = None

    def _get_sheet(self):
        """Get the Google Sheet worksheet (lazy loading)."""
        if self._sheet is None:
            creds = Credentials.from_service_account_file(
                self.config.credentials_file, scopes=self.SCOPES
            )
            client = gspread.authorize(creds)
            spreadsheet = client.open_by_key(self.config.spreadsheet_id)
            self._sheet = spreadsheet.worksheet(self.config.sheet_name)
        return self._sheet

    def _find_user_row(self, user_id: str) -> int | None:
        """Find the row number for a user by ws_id. Returns None if not found."""
        cell = self._get_sheet().find(str(user_id), in_column=1)
        return cell.row if cell else None

    def insert_or_append_user(self, user_id: str, username: str) -> bool:
        """
        Insert a new user if not exists.
        If user exists (by ws_id), ignore and return False.
        If user doesn't exist, create new row with (ws_id, ws_name, true) and return True.
        """
        if self._find_user_row(user_id) is not None:
            return False

        self._get_sheet().append_row([str(user_id), username, "true"])
        return True

    def can_be_reply(self, user_id: str) -> bool:
        """
        Check if auto_reply is true for the given user.
        Returns False if user not found or auto_reply is not 'true'.
        """
        row_num = self._find_user_row(user_id)
        if row_num is None:
            return False

        value = self._get_sheet().cell(row_num, 3).value
        return str(value).lower() == "true"

    def set_reply(self, user_id: str, value: bool) -> bool:
        """
        Set the auto_reply value for a user.
        Returns True if successful, False if user not found.
        """
        row_num = self._find_user_row(user_id)
        if row_num is None:
            return False

        self._get_sheet().update_cell(row_num, 3, "true" if value else "false")
        return True

from abc import ABC, abstractmethod

import httpx

from config import ChatbaseConfig, WhatsAppConfig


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

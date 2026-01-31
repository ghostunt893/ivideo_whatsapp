from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class UserMessage:
    sender_phone: str
    sender_name: str | None
    wa_id: str | None
    message_type: str
    content: str
    message_id: str
    timestamp: str

    @property
    def conversation_id(self) -> str:
        """Get conversation ID (first 12 chars of wa_id or phone)."""
        return (self.wa_id or self.sender_phone)[:8]

    def log(self) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n--- Processing Message {timestamp} ---")
        print(f"Username: {self.sender_name or 'Unknown'}")
        print(f"User ID (wa_id): {self.wa_id}")
        print(f"Phone: {self.sender_phone}")
        print(f"Type: {self.message_type}")
        print(f"Content: {self.content}")
        print(f"Message ID: {self.message_id}")
        print("---")

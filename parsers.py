from __future__ import annotations

from models import UserMessage


class WhatsAppMessageParser:
    """Parse WhatsApp webhook payload to extract user messages."""

    MESSAGE_TYPE_MAP = {
        "text": lambda msg: msg.get("text", {}).get("body"),
        "image": lambda _: "[Image]",
        "audio": lambda _: "[Audio]",
        "video": lambda _: "[Video]",
        "document": lambda _: "[Document]",
        "location": lambda _: "[Location]",
    }

    def parse(self, payload: dict) -> UserMessage | None:
        """Extract user message from webhook payload. Returns None for non-message events."""
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages")
                if not messages:
                    continue

                msg = messages[0]
                contacts = value.get("contacts", [])

                return UserMessage(
                    sender_phone=msg.get("from"),
                    sender_name=self._get_sender_name(contacts),
                    wa_id=self._get_wa_id(contacts),
                    message_type=msg.get("type"),
                    content=self._extract_content(msg),
                    message_id=msg.get("id"),
                    timestamp=msg.get("timestamp"),
                )
        return None

    def _get_sender_name(self, contacts: list) -> str | None:
        if contacts:
            return contacts[0].get("profile", {}).get("name")
        return None

    def _get_wa_id(self, contacts: list) -> str | None:
        if contacts:
            return contacts[0].get("wa_id")
        return None

    def _extract_content(self, msg: dict) -> str:
        msg_type = msg.get("type")
        extractor = self.MESSAGE_TYPE_MAP.get(msg_type, lambda _: f"[{msg_type}]")
        return extractor(msg)

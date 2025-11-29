from models import UserMessage
from services import AIService, MessagingService


class MessageHandler:
    """Orchestrates the message processing pipeline."""

    def __init__(self, ai_service: AIService, messaging_service: MessagingService):
        self.ai_service = ai_service
        self.messaging_service = messaging_service

    async def handle(self, user_msg: UserMessage) -> None:
        """Process user message: get AI response and send reply."""
        user_msg.log()

        ai_reply = await self.ai_service.get_response(
            message=user_msg.content,
            conversation_id=user_msg.conversation_id,
        )

        if ai_reply:
            await self.messaging_service.send_text(
                to=user_msg.sender_phone,
                message=ai_reply,
            )

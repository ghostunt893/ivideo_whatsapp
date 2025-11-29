from models import UserMessage
from services import AIService, MessagingService, GoogleSheetService

from config import google_sheet_config
sheet_service = GoogleSheetService(google_sheet_config)

class MessageHandler:
    """Orchestrates the message processing pipeline."""

    def __init__(self, ai_service: AIService, messaging_service: MessagingService):
        self.ai_service = ai_service
        self.messaging_service = messaging_service

    async def handle(self, user_msg: UserMessage) -> None:
        """Process user message: get AI response and send reply."""
        user_msg.log()

        created = sheet_service.insert_or_append_user(user_msg.wa_id, user_msg.sender_name)
        print(f"User created: {created}")

        if not sheet_service.can_be_reply(user_msg.wa_id):
            print('Skip for reply due to auto_reply is False')
            return

        try:
            ai_reply = await self.ai_service.get_response(
                message=user_msg.content,
                conversation_id=user_msg.conversation_id,
            )
            if ai_reply:
                if "真人客服將會儘速回覆您" in ai_reply:
                    sheet_service.set_reply(user_msg.wa_id, False)
                await self.messaging_service.send_text(
                    to=user_msg.sender_phone,
                    message=ai_reply,
                )
            else:
                raise Exception('no reply')
        except Exception as e:
            print('Exception caught:', e)
            pass

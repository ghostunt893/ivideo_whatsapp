import asyncio

from fastapi import APIRouter, Request, Response

from config import chatbase_config, whatsapp_config
from handlers import MessageHandler
from parsers import WhatsAppMessageParser
from services import ChatbaseService, WhatsAppService

router = APIRouter()

# Initialize services
message_parser = WhatsAppMessageParser()
ai_service = ChatbaseService(chatbase_config)
whatsapp_service = WhatsAppService(whatsapp_config)
message_handler = MessageHandler(ai_service, whatsapp_service)
print(f"Whatsapp config: {whatsapp_config.verify_token}")


@router.get("/")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    challenge = request.query_params.get("hub.challenge")
    token = request.query_params.get("hub.verify_token")

    result = whatsapp_service.verify_webhook(mode, token, challenge)
    if result:
        return Response(content=result, status_code=200)
    return Response(status_code=403)


@router.post("/")
async def receive_webhook(request: Request):
    body = await request.json()

    user_msg = message_parser.parse(body)
    if user_msg:
        asyncio.create_task(message_handler.handle(user_msg))

    return Response(status_code=200)

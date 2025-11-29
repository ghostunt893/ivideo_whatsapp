import asyncio
import json
from datetime import datetime

import httpx
from fastapi import BackgroundTasks, FastAPI, Request, Response

app = FastAPI()

VERIFY_TOKEN = "1CZT4R9TFsCTKV1Q8kBR9L00LcY6jwyo3QUzG"
ACCESS_TOKEN = "EAATuEvpZBSQ0BQLyqREThBhVZB1CMvh0OXEFFyk82IZBd5t2D4ZB2jkWkFpMY5YS7y0ewpz0eeOaMx8Y5kVAKZA2O6fWqax2IoI9kNqrcRndQijqLu170NfHHyZBRaqg6hbUKJiTglauJaovKtq1dbfZBp3FlwEhCTw9emHyeMYa8Vyal8FVZAZBxAuZARPGAiPoLxBwNRtUNzB6JzUTFqHEaxiJ6iNyLARMvBOPNV3LS5vZA92IOI2KQ1a4uADaLJVZBflFrBLyFfXcCZCSZBLyzoSHUBZAYJycNU1AKoK5bW12gZDZD"
PHONE_NUMBER_ID = "959567520567821"

# Chatbase API
CHATBASE_TOKEN = "b4567ace-fde5-4e9a-b1ec-e3db68448232"
CHATBASE_CHATBOT_ID = "Bf0Ads15J5ggxwM0w1jIz"


@app.get("/")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    challenge = request.query_params.get("hub.challenge")
    token = request.query_params.get("hub.verify_token")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("WEBHOOK VERIFIED")
        return Response(content=challenge, status_code=200)
    else:
        return Response(status_code=403)


def extract_user_message(payload: dict) -> dict | None:
    """Extract user message from WhatsApp webhook payload.
    Returns None if this is not a user-sent message (e.g., status updates).
    """
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            messages = value.get("messages")
            if messages:
                for msg in messages:
                    # Get sender info from contacts
                    contacts = value.get("contacts", [])
                    sender_name = None
                    if contacts:
                        sender_name = contacts[0].get("profile", {}).get("name")

                    # Extract message content based on type
                    msg_type = msg.get("type")
                    content = None
                    if msg_type == "text":
                        content = msg.get("text", {}).get("body")
                    elif msg_type == "image":
                        content = "[Image]"
                    elif msg_type == "audio":
                        content = "[Audio]"
                    elif msg_type == "video":
                        content = "[Video]"
                    elif msg_type == "document":
                        content = "[Document]"
                    elif msg_type == "location":
                        content = "[Location]"
                    else:
                        content = f"[{msg_type}]"

                    # wa_id is the WhatsApp user ID (phone number)
                    wa_id = None
                    if contacts:
                        wa_id = contacts[0].get("wa_id")

                    return {
                        "from": msg.get("from"),
                        "sender_name": sender_name,
                        "wa_id": wa_id,
                        "type": msg_type,
                        "content": content,
                        "message_id": msg.get("id"),
                        "timestamp": msg.get("timestamp"),
                    }
    return None


async def process_message(user_msg: dict):
    """Background task: Call Chatbase AI and send response to WhatsApp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n--- Processing Message {timestamp} ---")
    print(f"Username: {user_msg['sender_name'] or 'Unknown'}")
    print(f"User ID (wa_id): {user_msg['wa_id']}")
    print(f"Phone: {user_msg['from']}")
    print(f"Type: {user_msg['type']}")
    print(f"Content: {user_msg['content']}")
    print(f"Message ID: {user_msg['message_id']}")
    print("---")

    # Call Chatbase API to get AI response
    conversation_id = (user_msg['wa_id'] or user_msg['from'])[:14]
    chatbase_url = "https://www.chatbase.co/api/v1/chat"
    chatbase_headers = {
        "Authorization": f"Bearer {CHATBASE_TOKEN}",
        "Content-Type": "application/json",
    }
    chatbase_payload = {
        "chatbotId": CHATBASE_CHATBOT_ID,
        "messages": [
            {
                "role": "user",
                "content": user_msg['content'],
            }
        ],
        "conversationId": conversation_id,
        "model": "gpt-4o",
        "temperature": 0.1,
        "stream": False,
    }

    async with httpx.AsyncClient() as client:
        chatbase_response = await client.post(
            chatbase_url, headers=chatbase_headers, json=chatbase_payload
        )
        print(f"Chatbase API response: {chatbase_response.status_code}")
        print(chatbase_response.text)

        # Extract AI response text
        ai_reply = ""
        if chatbase_response.status_code == 200:
            chatbase_data = chatbase_response.json()
            ai_reply = chatbase_data.get("text", "")
            print(f"AI Reply: {ai_reply}")

        # Send WhatsApp message with AI response
        if ai_reply:
            whatsapp_url = f"https://graph.facebook.com/v22.0/{PHONE_NUMBER_ID}/messages"
            whatsapp_headers = {
                "Authorization": f"Bearer {ACCESS_TOKEN}",
                "Content-Type": "application/json",
            }
            whatsapp_payload = {
                "messaging_product": "whatsapp",
                "to": user_msg['from'],
                "type": "text",
                "text": {"body": ai_reply},
            }

            response = await client.post(
                whatsapp_url, headers=whatsapp_headers, json=whatsapp_payload
            )
            print(f"WhatsApp API response: {response.status_code}")
            print(response.text)


@app.post("/")
async def receive_webhook(request: Request):
    body = await request.json()

    # Only process user messages, ignore status updates
    user_msg = extract_user_message(body)
    if user_msg:
        # Process in background - don't block webhook response
        asyncio.create_task(process_message(user_msg))

    return Response(status_code=200)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

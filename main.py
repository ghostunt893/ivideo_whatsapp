import json
from datetime import datetime

import httpx
from fastapi import FastAPI, Request, Response

app = FastAPI()

VERIFY_TOKEN = "1CZT4R9TFsCTKV1Q8kBR9L00LcY6jwyo3QUzG"
ACCESS_TOKEN = "EAATuEvpZBSQ0BQLyqREThBhVZB1CMvh0OXEFFyk82IZBd5t2D4ZB2jkWkFpMY5YS7y0ewpz0eeOaMx8Y5kVAKZA2O6fWqax2IoI9kNqrcRndQijqLu170NfHHyZBRaqg6hbUKJiTglauJaovKtq1dbfZBp3FlwEhCTw9emHyeMYa8Vyal8FVZAZBxAuZARPGAiPoLxBwNRtUNzB6JzUTFqHEaxiJ6iNyLARMvBOPNV3LS5vZA92IOI2KQ1a4uADaLJVZBflFrBLyFfXcCZCSZBLyzoSHUBZAYJycNU1AKoK5bW12gZDZD"
PHONE_NUMBER_ID = "959567520567821"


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


@app.post("/")
async def receive_webhook(request: Request):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n\nWebhook received {timestamp}\n")
    body = await request.json()
    print(json.dumps(body, indent=2))

    # # Send WhatsApp message
    # url = f"https://graph.facebook.com/v22.0/{PHONE_NUMBER_ID}/messages"
    # headers = {
    #     "Authorization": f"Bearer {ACCESS_TOKEN}",
    #     "Content-Type": "application/json",
    # }
    # payload = {
    #     "messaging_product": "whatsapp",
    #     "to": "886937762589",
    #     "type": "template",
    #     "template": {"name": "hello_world", "language": {"code": "en_US"}},
    # }
    #
    # async with httpx.AsyncClient() as client:
    #     response = await client.post(url, headers=headers, json=payload)
    #     print(f"WhatsApp API response: {response.status_code}")
    #     print(response.text)

    return Response(status_code=200)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from dataclasses import dataclass


@dataclass
class WhatsAppConfig:
    verify_token: str
    access_token: str
    phone_number_id: str
    api_version: str = "v22.0"

    @property
    def api_base_url(self) -> str:
        return f"https://graph.facebook.com/{self.api_version}"


@dataclass
class ChatbaseConfig:
    token: str
    chatbot_id: str
    model: str = "gpt-4o"
    temperature: float = 0.1
    stream: bool = False


# Initialize configs
whatsapp_config = WhatsAppConfig(
    verify_token="1CZT4R9TFsCTKV1Q8kBR9L00LcY6jwyo3QUzG",
    access_token="EAATuEvpZBSQ0BQLyqREThBhVZB1CMvh0OXEFFyk82IZBd5t2D4ZB2jkWkFpMY5YS7y0ewpz0eeOaMx8Y5kVAKZA2O6fWqax2IoI9kNqrcRndQijqLu170NfHHyZBRaqg6hbUKJiTglauJaovKtq1dbfZBp3FlwEhCTw9emHyeMYa8Vyal8FVZAZBxAuZARPGAiPoLxBwNRtUNzB6JzUTFqHEaxiJ6iNyLARMvBOPNV3LS5vZA92IOI2KQ1a4uADaLJVZBflFrBLyFfXcCZCSZBLyzoSHUBZAYJycNU1AKoK5bW12gZDZD",
    phone_number_id="959567520567821",
)

chatbase_config = ChatbaseConfig(
    token="b4567ace-fde5-4e9a-b1ec-e3db68448232",
    chatbot_id="Bf0Ads15J5ggxwM0w1jIz",
)

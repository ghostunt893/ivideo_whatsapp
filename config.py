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
    access_token="EAATuEvpZBSQ0BQLQJ83gVfV9lVORWlZBQD3oYvabcdVqHKsQLu9ZAFZAMKPZAji2gl4IbQN9egZApDepz4KPrTtfdEERJTZAsmS87Gj2x9GM7GbkZApADphi2F1yH2MrUQqFdHGqtoQtBJZBVpvrtSfYMyQ78ckt5fU7OEUJfxxltPdZAPgRDOrDgfjh4SUjw3fPeZBpQZDZD",
    phone_number_id="959567520567821",
)

chatbase_config = ChatbaseConfig(
    token="b4567ace-fde5-4e9a-b1ec-e3db68448232",
    chatbot_id="Bf0Ads15J5ggxwM0w1jIz",
)


@dataclass
class GoogleSheetConfig:
    spreadsheet_id: str
    sheet_name: str
    credentials_file: str = "credentials.json"


google_sheet_config = GoogleSheetConfig(
    spreadsheet_id="1DGuhZ34cwe-cKYAtElfJbV8YKp7cJRU40QtIG4Zw4Uo",
    sheet_name="contacts",
)

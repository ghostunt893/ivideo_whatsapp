import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load environment variables from a local .env file for non-container runs.
load_dotenv()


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
    model: str = "gpt-5"
    temperature: float = 0.1
    stream: bool = False


@dataclass
class GoogleSheetConfig:
    spreadsheet_id: str
    sheet_name: str
    credentials_file: str = "credentials.json"


# Initialize configs from environment variables
whatsapp_config = WhatsAppConfig(
    verify_token=os.environ["WHATSAPP_VERIFY_TOKEN"],
    access_token=os.environ["WHATSAPP_ACCESS_TOKEN"],
    phone_number_id=os.environ["WHATSAPP_PHONE_NUMBER_ID"],
)

chatbase_config = ChatbaseConfig(
    token=os.environ["CHATBASE_TOKEN"],
    chatbot_id=os.environ["CHATBASE_CHATBOT_ID"],
)

google_sheet_config = GoogleSheetConfig(
    spreadsheet_id=os.environ["GOOGLE_SPREADSHEET_ID"],
    sheet_name=os.environ["GOOGLE_SHEET_NAME"],
)

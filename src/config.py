"""
Configuration loader.

Reads settings from environment variables (populated via a `.env` file
in local development, or real environment variables in production/CI).
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    ebay_client_id: str = os.getenv("EBAY_CLIENT_ID", "")
    ebay_client_secret: str = os.getenv("EBAY_CLIENT_SECRET", "")
    ebay_env: str = os.getenv("EBAY_ENV", "PRODUCTION")
    ebay_marketplace_id: str = os.getenv("EBAY_MARKETPLACE_ID", "EBAY_US")

    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")
    discord_webhook_url: str = os.getenv("DISCORD_WEBHOOK_URL", "")

    @property
    def ebay_oauth_url(self) -> str:
        if self.ebay_env.upper() == "SANDBOX":
            return "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
        return "https://api.ebay.com/identity/v1/oauth2/token"

    @property
    def ebay_browse_api_url(self) -> str:
        if self.ebay_env.upper() == "SANDBOX":
            return "https://api.sandbox.ebay.com/buy/browse/v1/item_summary/search"
        return "https://api.ebay.com/buy/browse/v1/item_summary/search"

    def validate(self) -> None:
        missing = []
        if not self.ebay_client_id:
            missing.append("EBAY_CLIENT_ID")
        if not self.ebay_client_secret:
            missing.append("EBAY_CLIENT_SECRET")
        if missing:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing)}. "
                "Copy .env.example to .env and fill in your eBay API credentials."
            )


config = Config()

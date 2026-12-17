"""Optional integrations are configured through the process environment."""
from os import getenv

API_KEY = getenv("API_KEY")
API_SECRET = getenv("API_SECRET")
TGBOT_TOKEN = getenv("TGBOT_TOKEN")
TGCHANNEL = getenv("TGCHANNEL")
LOGGER_NAME = getenv("LOGGER_NAME", "candle-ledger")

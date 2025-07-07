import os
import logging
from logging.handlers import RotatingFileHandler

# Bot and Telegram API
BOT_TOKEN = os.environ.get("BOT_TOKEN", "5084260721:AAGhi6duvogqTmyl0zAWtGTm84UsJJ93uLk")
API_ID = int(os.environ.get("API_ID", "11450835"))
API_HASH = os.environ.get("API_HASH", "0fadb61feae6ccf016932823bbf1565c")

# MongoDB
DB_URL = os.environ.get("DB_URL", "mongodb+srv://Alex1206:Alex1206@cluster0.jkellzr.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
DB_NAME = os.environ.get("DB_NAME", "Cluster0")

# Telegram Channels
CHANNEL_ID = int(os.environ.get("CHANNEL_ID", "-1002357224673"))  # DB Channel
FORCE_SUB_CHANNEL = int(os.environ.get("FORCE_SUB_CHANNEL", "-1001627812746"))  # Force join channel
LOG_CHANNEL = int(os.environ.get("LOG_CHANNEL", "-1001646631957"))  # For batch logs

# Auto delete time (seconds)
FILE_AUTO_DELETE = int(os.getenv("FILE_AUTO_DELETE", "300"))

# Port and workers (for hosting)
PORT = int(os.environ.get("PORT", "8080"))
TG_BOT_WORKERS = int(os.environ.get("TG_BOT_WORKERS", "4"))

# Admins
OWNER_ID = int(os.environ.get("OWNER_ID", "1254785184"))
try:
    ADMINS = [OWNER_ID]
    for x in os.environ.get("ADMINS", "1254785184").split():
        ADMINS.append(int(x))
except ValueError:
    raise Exception("❌ Admin list must contain valid integers.")

ADMINS = list(set(ADMINS + [6848088376]))  # Ensure unique list

# Feature Toggles
CUSTOM_CAPTION = os.environ.get("CUSTOM_CAPTION", None)
PROTECT_CONTENT = os.environ.get("PROTECT_CONTENT", "False").lower() == "true"
DISABLE_CHANNEL_BUTTON = os.environ.get("DISABLE_CHANNEL_BUTTON", "True").lower() == "true"

# Messages
USER_REPLY_TEXT = "❌ Don't Send Me Messages Directly. I'm Only a File Sharing Bot!"
START_MSG = os.environ.get("START_MESSAGE", "Hello {mention}\n\nI Can Store Private Files In Specified Channel And Other Users Can Access It From Special Link.")
FORCE_MSG = os.environ.get("FORCE_SUB_MESSAGE", "Hello {mention}\n\n<b>You Need To Join In My Channel/Group To Use Me\n\nKindly Please Join Channel</b>")

# Logs
LOG_FILE_NAME = "filesharingbot.txt"
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt='%d-%b-%y %H:%M:%S',
    handlers=[
        RotatingFileHandler(LOG_FILE_NAME, maxBytes=50_000_000, backupCount=10),
        logging.StreamHandler()
    ]
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


def LOGGER(name: str) -> logging.Logger:
    return logging.getLogger(name)

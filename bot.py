from aiohttp import web
from plugins import web_server
import pyromod.listen
from pyrogram import Client
from pyrogram.enums import ParseMode
import pyrogram.utils
import sys
from datetime import datetime
from config import (
    API_HASH,
    API_ID,
    LOGGER,
    BOT_TOKEN,
    TG_BOT_WORKERS,
    FORCE_SUB_CHANNEL,
    CHANNEL_ID,
    PORT
)

# Optional: adjust if using very low channel IDs
pyrogram.utils.MIN_CHANNEL_ID = -1009999999999


class Bot(Client):
    def __init__(self):
        super().__init__(
            name="Bot",
            api_id=API_ID,
            api_hash=API_HASH,
            bot_token=BOT_TOKEN,
            plugins={"root": "plugins"},
            workers=TG_BOT_WORKERS
        )
        self.LOGGER = LOGGER

    async def start(self):
        await super().start()
        self.uptime = datetime.now()

        # Get bot username
        bot_user = await self.get_me()
        self.username = bot_user.username

        # Set force subscribe invite link (if any)
        if FORCE_SUB_CHANNEL:
            try:
                chat = await self.get_chat(FORCE_SUB_CHANNEL)
                invite_link = chat.invite_link or await self.export_chat_invite_link(FORCE_SUB_CHANNEL)
                self.invitelink = invite_link
            except Exception as e:
                self.LOGGER(__name__).warning(e)
                self.LOGGER(__name__).error("⚠️ Failed to fetch Force Sub invite link. Ensure bot is admin.")
                sys.exit()

        # Check DB channel access and assign
        try:
            db_channel = await self.get_chat(CHANNEL_ID)
            self.db_channel = db_channel

            # Test message (for write permission)
            test = await self.send_message(chat_id=db_channel.id, text="✅ DB Channel Connected!")
            await test.delete()
        except Exception as e:
            self.LOGGER(__name__).warning(e)
            self.LOGGER(__name__).error("❌ Bot is not admin in DB Channel or invalid CHANNEL_ID.")
            sys.exit()

        # Global parse mode
        self.set_parse_mode(ParseMode.HTML)

        # Start web server (optional for uptime monitor/ping)
        app = web.AppRunner(await web_server())
        await app.setup()
        await web.TCPSite(app, "0.0.0.0", PORT).start()

        # Log startup
        self.LOGGER(__name__).info(f"✅ Bot Started as @{self.username}")
        self.LOGGER(__name__).info("💖 Powered by https://t.me/Madflix_Bots")

    async def stop(self, *args):
        await super().stop()
        self.LOGGER(__name__).info("🛑 Bot Stopped.")

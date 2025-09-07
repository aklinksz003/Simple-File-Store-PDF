from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot import Bot
from config import ADMINS, CHANNEL_ID, LOG_CHANNEL
from helper_func import get_message_id
from pyrogram.errors import FloodWait
import asyncio, re


@Client.on_message(filters.private & filters.user(ADMINS) & filters.command('batch'))
async def batch_handler(client: Client, message: Message):
    args = message.text.split()
    if len(args) != 3:
        return await message.reply("❗Usage:\n/batch <first_msg_link> <last_msg_link>")

    try:
        first_link = args[1]
        last_link = args[2]

        # Extract channel id and message ids
        def extract(link):
            match = re.search(r"(?:https?://)?t\.me/c/(\d+)/(\d+)", link)
            if not match:
                raise ValueError("Invalid link format.")
            return int("-100" + match.group(1)), int(match.group(2))

        chat_id_1, msg_id_1 = extract(first_link)
        chat_id_2, msg_id_2 = extract(last_link)

        if chat_id_1 != chat_id_2:
            return await message.reply("⚠️ Both links must be from the same channel.")

        messages_to_copy = []
        for msg_id in range(msg_id_1, msg_id_2 + 1):
            while True:
                try:
                    msg = await client.get_messages(chat_id_1, msg_id)
                    if msg and not msg.empty and not msg.service:
                        messages_to_copy.append(msg)
                    break
                except FloodWait as e:
                    await asyncio.sleep(e.value)

        if not messages_to_copy:
            return await message.reply("⚠️ No messages found in the given range.")

        copied_ids = []
        for msg in messages_to_copy:
            while True:
                try:
                    copied = await msg.copy(CHANNEL_ID)
                    copied_ids.append(copied.id)
                    break
                except FloodWait as e:
                    await asyncio.sleep(e.value)
                except Exception:
                    break

        # Log the copied message IDs in the LOG_CHANNEL
        id_list_text = " ".join(str(mid) for mid in copied_ids)
        log_msg = await client.send_message(LOG_CHANNEL, f"🗂️ New Batch Stored\nMessage IDs:\n\n{id_list_text}")

        # Use log message ID as the batch_id in the link
        batch_id = log_msg.id
        link = f"https://aklinksz1206.blogspot.com/2024/10/alex-movies-bot.html?start={batch_id}"

        reply_markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔁 Share URL", url=f'https://telegram.me/share/url?url={link}')]
        ])
        await message.reply_text(f"<b>✅ Batch Link Created</b>\n\n{link}", quote=True, reply_markup=reply_markup)

    except Exception as e:
        await message.reply(f"❌ Error: `{str(e)}`")


@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command('genlink'))
async def link_generator(client: Client, message: Message):
    while True:
        try:
            channel_message = await client.ask(
                text="📨 Forward message from the DB Channel (with quotes)\n\nOr send the DB Channel post link:",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        msg_id = await get_message_id(client, channel_message)
        if not msg_id:
            await channel_message.reply("❌ Error\n\nThis message is not from the DB Channel or link is invalid.", quote=True)
            continue

        try:
            original_msg = await client.get_messages(client.db_channel.id, msg_id)

            while True:
                try:
                    copied = await original_msg.copy(CHANNEL_ID)
                    break
                except FloodWait as e:
                    await asyncio.sleep(e.value)

            log_msg = await client.send_message(LOG_CHANNEL, f"{copied.id}")
            batch_id = log_msg.id

        except Exception as e:
            return await message.reply(f"❌ Error: `{str(e)}`")

        link = f"https://aklinksz1206.blogspot.com/2024/10/alex-movies-bot.html?start={batch_id}"

        reply_markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔁 Share URL", url=f'https://telegram.me/share/url?url={link}')]
        ])
        return await channel_message.reply_text(f"<b>✅ Here is your Link</b>\n\n{link}", quote=True, reply_markup=reply_markup)

from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot import Bot
from config import ADMINS, CHANNEL_ID, LOG_CHANNEL
from helper_func import encode, get_message_id
import re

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
            msg = await client.get_messages(chat_id_1, msg_id)
            if msg and not msg.empty and not msg.service:
                messages_to_copy.append(msg)

        if not messages_to_copy:
            return await message.reply("⚠️ No messages found in the given range.")

        copied_ids = []
        for msg in messages_to_copy:
            copied = await msg.copy(LOG_CHANNEL)
            copied_ids.append(copied.id)

        # Send the list of new IDs to DB_CHANNEL
        id_list_text = " ".join(str(mid) for mid in copied_ids)
        await client.send_message(LOG_CHANNEL, f"🗂️ New Batch Stored\nMessage IDs:\n{id_list_text}")

        # Generate encoded batch link
        start_id = copied_ids[0]
        end_id = copied_ids[-1]
        encoded = await encode(f"get-{start_id * abs(LOG_CHANNEL)}-{end_id * abs(LOG_CHANNEL)}")
        link = f"https://aklinksz1206.blogspot.com/2024/10/alex-movies-bot.html?start={encoded}"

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
            channel_message = await client.ask(text = "Forward Message From The DB Channel (With Quotes)..\n\nOr Send The DB Channel Post link", chat_id = message.from_user.id, filters=(filters.forwarded | (filters.text & ~filters.forwarded)), timeout=60)
        except:
            return
        msg_id = await get_message_id(client, channel_message)
        if msg_id:
            break
        else:
            await channel_message.reply("❌ Error\n\nThis Forwarded Post Is Not From My DB Channel Or This Link Is Not Taken From DB Channel", quote = True)
            continue

    base64_string = await encode(f"get-{batch_id}")
    link = f"https://aklinksz1206.blogspot.com/2024/10/alex-movies-bot.html?start={base64_string}"
    
    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🔁 Share URL", url=f'https://telegram.me/share/url?url={link}')]])
    await channel_message.reply_text(f"<b>Here Is Your Link</b>\n\n{link}", quote=True, reply_markup=reply_markup)







# Jishu Developer 
# Don't Remove Credit 🥺
# Telegram Channel @Madflix_Bots
# Backup Channel @JishuBotz
# Developer @JishuDeveloper

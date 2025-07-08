import os, asyncio, humanize, re
from pyrogram import Client, filters, __version__
from pyrogram.enums import ParseMode
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.errors import FloodWait, UserIsBlocked, InputUserDeactivated
from bot import Bot
from config import ADMINS, FORCE_MSG, START_MSG, CUSTOM_CAPTION, DISABLE_CHANNEL_BUTTON, PROTECT_CONTENT, FILE_AUTO_DELETE, LOG_CHANNEL, CHANNEL_ID
from helper_func import subscribed
from database.database import add_user, del_user, full_userbase, present_user

file_auto_delete = humanize.naturaldelta(FILE_AUTO_DELETE)

@Bot.on_message(filters.command('start') & filters.private & subscribed)
async def start_command(client: Client, message: Message):
    user_id = message.from_user.id
    if not await present_user(user_id):
        try:
            await add_user(user_id)
        except:
            pass

    text = message.text
    if len(text) > 7:
        try:
            batch_id = int(text.split(" ", 1)[1])
        except ValueError:
            return await message.reply("❌ Invalid link.")

        temp_msg = await message.reply("⏳ Fetching files...")

        try:
            log_msg = await client.get_messages(LOG_CHANNEL, batch_id)
            match = re.search(r"Message IDs:\n(.+)", log_msg.text)
            if not match:
                return await temp_msg.edit("❌ Couldn't extract file IDs from batch.")
            
            id_list = match.group(1).strip().split()
            ids = [int(mid) for mid in id_list]
        except Exception as e:
            return await temp_msg.edit(f"❌ Error reading batch:\n<code>{str(e)}</code>")

        await temp_msg.delete()

        await send_bulk_files(client, message.chat.id, ids, file_auto_delete)
        return

    reply_markup = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("😊 About Me", callback_data="about"),
                InlineKeyboardButton("🔒 Close", callback_data="close")
            ]
        ]
    )
    await message.reply_text(
        text=START_MSG.format(
            first=message.from_user.first_name,
            last=message.from_user.last_name,
            username=None if not message.from_user.username else '@' + message.from_user.username,
            mention=message.from_user.mention,
            id=message.from_user.id
        ),
        reply_markup=reply_markup,
        disable_web_page_preview=True,
        quote=True
    )


async def send_bulk_files(client, user_id, ids, file_auto_delete):
    progress = await client.send_message(user_id, "📦 Sending files...")
    sent_msgs = []
    total = len(ids)

    for index, mid in enumerate(ids, start=1):
        try:
            msg = await client.get_messages(CHANNEL_ID, mid)

            if bool(CUSTOM_CAPTION) and msg.document:
                caption = CUSTOM_CAPTION.format(
                    previouscaption=msg.caption.html if msg.caption else "",
                    filename=msg.document.file_name
                )
            else:
                caption = msg.caption.html if msg.caption else ""

            reply_markup = msg.reply_markup if DISABLE_CHANNEL_BUTTON else None

            try:
                copied_msg = await msg.copy(
                    chat_id=user_id,
                    caption=caption,
                    parse_mode=ParseMode.HTML,
                    reply_markup=reply_markup,
                    protect_content=PROTECT_CONTENT
                )
                sent_msgs.append(copied_msg)
            except FloodWait as e:
                await asyncio.sleep(e.x)
                copied_msg = await msg.copy(
                    chat_id=user_id,
                    caption=caption,
                    parse_mode=ParseMode.HTML,
                    reply_markup=reply_markup,
                    protect_content=PROTECT_CONTENT
                )
                sent_msgs.append(copied_msg)
            except Exception as e:
                print(f"❌ Failed to send msg {mid}: {e}")
                continue

            await asyncio.sleep(0.8)

            if index % 10 == 0 or index == total:
                try:
                    await progress.edit(f"📤 Sending {index} of {total} files...")
                except:
                    pass

        except Exception as e:
            print(f"Error fetching message {mid}: {e}")
            continue

    try:
        await progress.edit("✅ All files sent successfully!")
    except:
        pass

    k = await client.send_message(
        user_id,
        f"<b>❗️ <u>IMPORTANT</u> ❗️</b>\n\nThis Video / File Will Be Deleted In {file_auto_delete}.\n\n📌 Please Forward This Video / File To Somewhere Else And Start Downloading There."
    )

    asyncio.create_task(delete_files(sent_msgs, client, k))


async def delete_files(messages, client, k):
    await asyncio.sleep(FILE_AUTO_DELETE)
    for msg in messages:
        try:
            await client.delete_messages(chat_id=msg.chat.id, message_ids=[msg.id])
        except Exception as e:
            print(f"❌ Failed to delete {msg.id}: {e}")
    await k.edit_text("✅ Your Video / File Is Successfully Deleted.")

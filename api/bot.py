import os
import html
import logging
import asyncio
import datetime
import json
from http.server import BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import (
    Application,
    ContextTypes,
    ChatJoinRequestHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# =====================================================================
# 🪄 𝐌.𝐊 𝐁𝐎𝐓 𝐒𝐄𝐓𝐔𝐏 𝐓𝐄𝐌𝐏𝐋𝐀𝐓𝐄 🪄
# =====================================================================

BRAND_NAME = "𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑"
BOT_NAME = "𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐁𝐎𝐓"
BOT_USERNAME = "@MK_PREMIUM_VIP_BOT"
TELEGRAM_BOT_TOKEN = os.environ.get("BOT_TOKEN", "9239004819:AAFu8_2--z8n7OmteZsUe8esmitVFzcTohM")

LOG_CHANNEL_ID = -1003724080321
BROADCAST_CHANNEL_ID = -1003770321016

USERS_DB_FILE = "/tmp/users_db_mk_bot1.json"
JOIN_COUNTER_FILE = "/tmp/join_counter_mk1.txt"
START_COUNTER_FILE = "/tmp/start_counter_mk1.txt"

CHANNEL_LINK = "https://t.me/+FdbFgVgsoT41ZGU8"
ADMIN_USERNAME = "https://t.me/MK_TRADER586"
ADMIN_USER_ID = 7588675873
PHOTO_URL = "https://i.postimg.cc/4nRdvZ79/file-00000000f56082118b205bedf79869e1.png"

def ce(emoji_id: str, fallback: str) -> str:
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'

def get_join_post_caption(user_first_name):
    safe_first_name = html.escape(user_first_name)
    return (
        f'{ce("5224607267797606837", "⚡")} 𝐖𝐀𝐍𝐓 𝟏𝟎 𝐅𝐑𝐄𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐒𝐈𝐆𝐍𝐀𝐋𝐒? {ce("5224607267797606837", "⚡")}\n\n'
        f'{ce("5870734657384877785", "👋")} 𝐇𝐞𝐥𝐥𝐨, {safe_first_name}!\n'
        f'{ce("5958376256788502078", "👑")} 𝐖𝐞𝐥𝐜𝐨𝐦𝐞 𝐭𝐨 {BRAND_NAME} {ce("5994453058656931434", "🖤")}\n\n'
        f'{ce("5958376256788502078", "💎")} 𝐖𝐇𝐀𝐓 𝐘𝐎𝐔\'𝐋𝐋 𝐆𝐄𝐓:\n'
        f'{ce("5206607081334906820", "✅")} 𝟏𝟎 𝐅𝐫𝐞𝐞 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐒𝐢𝐠𝐧𝐚𝐥𝐬 {ce("5231200819986047254", "📊")}\n'
        f'{ce("5449683594425410231", "📈")} 𝐌𝐚𝐫𝐤𝐞𝐭 𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 & 𝐒𝐞𝐭𝐮𝐩𝐬 {ce("5935847413859225147", "🎯")}\n'
        f'{ce("5447183459602669338", "📉")} 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐒𝐭𝐫𝐚𝐭𝐞𝐠𝐢𝐞𝐬 & 𝐈𝐧𝐬𝐢𝐠𝐡𝐭𝐬 {ce("5422439311196834318", "💡")}\n'
        f'{ce("5958376256788502078", "💎")} 𝐕𝐈𝐏 𝐂𝐡𝐚𝐧𝐧𝐞𝐥 𝐔𝐩𝐝𝐚𝐭𝐞𝐬 {ce("5415655814079723871", "🚀")}\n\n'
        f'{ce("5415655814079723871", "🚀")} 𝐉𝐎𝐈𝐍 𝐍𝐎𝐖 — 𝐒𝐓𝐀𝐘 𝐂𝐎𝐍𝐍𝐄𝐂𝐓𝐄𝐃!\n\n'
        f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n'
        f'{CHANNEL_LINK}\n\n'
        f'{ce("5958376256788502078", "👑")} {BRAND_NAME} | 𝐕𝐈𝐏 𝐙𝐎𝐍𝐄 {ce("5224607267797606837", "⚡")}'
    )

# =====================================================================

def get_next_count(file_path):
    try:
        count = 1
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    count = int(content) + 1
        with open(file_path, "w") as f:
            f.write(str(count))
        return count
    except Exception as e:
        print(f"Counter error: {e}")
        return 1

def save_user_id(user_id):
    try:
        users = set()
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    users = set(json.loads(content))
        users.add(user_id)
        with open(USERS_DB_FILE, "w") as f:
            f.write(json.dumps(list(users)))
    except Exception as e:
        print(f"User save error: {e}")

def get_saved_users():
    try:
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    return set(json.loads(content))
        return set()
    except Exception:
        return set()

# ==========================================
# 🌟 DATA LOG FUNCTION
# ==========================================
async def send_data_to_log_channel(update: Update, context: ContextTypes.DEFAULT_TYPE, source_action: str):
    try:
        user = update.effective_user if update.effective_user else getattr(update.chat_join_request, 'from_user', None)
        if not user:
            return

        user_id = user.id
        save_user_id(user_id)

        username = f"@{user.username}" if user.username else "No Username"
        first_name = user.first_name or "Trader"
        last_name = user.last_name or ""
        full_name = f"{first_name} {last_name}".strip()

        channel_name = "N/A"
        if update.chat_join_request:
            channel_name = update.chat_join_request.chat.title or "Unknown Channel"
        elif update.effective_chat and update.effective_chat.type in ['group', 'supergroup', 'channel']:
            channel_name = update.effective_chat.title or "Unknown Channel"

        safe_username = html.escape(username)
        safe_full_name = html.escape(full_name)
        safe_channel_name = html.escape(channel_name)
        safe_source = html.escape(source_action)

        if "Join Request" in source_action:
            count_val = get_next_count(JOIN_COUNTER_FILE)
            count_label = f'{ce("5231200819986047254", "📊")} 𝐑𝐞𝐪𝐮𝐞𝐬𝐭𝐬'
        else:
            count_val = get_next_count(START_COUNTER_FILE)
            count_label = f'{ce("5231200819986047254", "📊")} 𝐒𝐭𝐚𝐫𝐭𝐬'

        pkt_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        current_time = pkt_time.strftime("%d %b %Y, %I:%M %p")

        log_msg = (
            f'{ce("5438496463044752972", "⭐")} 𝐍𝐄𝐖 𝐔𝐒𝐄𝐑 𝐃𝐀𝐓𝐀 𝐂𝐀𝐏𝐓𝐔𝐑𝐄𝐃 {ce("5438496463044752972", "⭐")}\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce("5931415565955503486", "🤖")} 𝐁𝐨𝐭 𝐍𝐚𝐦𝐞: {BOT_NAME}\n'
            f'{ce("5958376256788502078", "👑")} 𝐁𝐫𝐚𝐧𝐝: {BRAND_NAME}\n'
            f'{ce("5877485980901971030", "🆔")} 𝐔𝐬𝐞𝐫 𝐈𝐃: {user_id}\n'
            f'{ce("5879770735999717115", "🕵🏻‍♂️")} 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: {safe_username}\n'
            f'{ce("5879770735999717115", "📛")} 𝐍𝐚𝐦𝐞: {safe_full_name}\n'
            f'{ce("5424818078833715060", "📢")} 𝐂𝐡𝐚𝐧𝐧𝐞𝐥: {safe_channel_name}\n'
            f'{count_label}: #{count_val}\n'
            f'{ce("5413879192267805083", "🕐")} 𝐓𝐢𝐦𝐞: {current_time}\n'
            f'{ce("5877396173135811032", "📱")} 𝐒𝐨𝐮𝐫𝐜𝐞: {safe_source}\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce("5424972470023104089", "🔥")} 𝐁𝐨𝐭: {BOT_USERNAME} {ce("4996980495100150380", "❤️")}'
        )

        try:
            photos = await context.bot.get_user_profile_photos(user_id=user_id, limit=1)
            if photos.total_count > 0:
                file_id = photos.photos[0][-1].file_id
                await context.bot.send_photo(
                    chat_id=LOG_CHANNEL_ID,
                    photo=file_id,
                    caption=log_msg,
                    parse_mode="HTML"
                )
            else:
                await context.bot.send_message(
                    chat_id=LOG_CHANNEL_ID,
                    text=log_msg + f'\n\n<i>({ce("5447644880824181073", "⚠️")} 𝐔𝐒𝐄𝐑 𝐇𝐀𝐒 𝐍𝐎 𝐏𝐑𝐎𝐅𝐈𝐋𝐄 𝐏𝐇𝐎𝐓𝐎 {ce("5260293700088511294", "☠️")})</i>',
                    parse_mode="HTML"
                )
        except Exception as inner_e:
            print(f"Photo sending error: {inner_e}")
            await context.bot.send_message(
                chat_id=LOG_CHANNEL_ID,
                text=log_msg,
                parse_mode="HTML"
            )
    except Exception as e:
        print(f"Log error: {e}")

# ==========================================
# 🎯 JOIN REQUEST POST SENDER
# ==========================================
async def send_first_post(chat_id, user, context):
    try:
        user_first_name = user.first_name if user and user.first_name else "User"
        caption_text_1 = get_join_post_caption(user_first_name)

        keyboard_1 = [
            [InlineKeyboardButton(
                "𝙹𝙾𝙸𝙽 𝙼.𝙺 𝙿𝚁𝙴𝙼𝙸𝚄𝙼 𝚅𝙸𝙿 𝙲𝙷𝙰𝙽𝙽𝙴𝙻",
                url=CHANNEL_LINK,
                api_kwargs={
                    "style": "primary",
                    "icon_custom_emoji_id": "5271604874419647061"
                }
            )]
        ]

        await context.bot.send_photo(
            chat_id=chat_id,
            photo=PHOTO_URL,
            caption=caption_text_1,
            reply_markup=InlineKeyboardMarkup(keyboard_1),
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"First post error: {e}")

async def handle_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = update.chat_join_request
    if not req:
        return

    user = req.from_user
    await send_data_to_log_channel(update, context, "Channel Join Request")
    await send_first_post(user.id, user, context)

# ==========================================
# 🚀 COMMAND & BROADCAST HANDLERS
# ==========================================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await send_data_to_log_channel(update, context, "Bot /start Command")

    user_name = html.escape(user.first_name) if user and user.first_name else "User"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "𝐉𝐎𝐈𝐍 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋",
            url=CHANNEL_LINK,
            api_kwargs={
                "style": "success",
                "icon_custom_emoji_id": "5424818078833715060"
            }
        )],
        [InlineKeyboardButton(
            "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑",
            url=ADMIN_USERNAME,
            api_kwargs={
                "style": "danger",
                "icon_custom_emoji_id": "5958376256788502078"
            }
        )]
    ])
    await update.message.reply_text(
        f'{ce("5870734657384877785", "👋")} 𝐇𝐞𝐥𝐥𝐨, {user_name}!\n\n'
        f'{ce("5958376256788502078", "👑")} <b>{BOT_NAME}</b> 𝐢𝐬 𝐚𝐜𝐭𝐢𝐯𝐞.',
        reply_markup=kb,
        parse_mode="HTML",
        disable_web_page_preview=True
    )

async def channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "𝐉𝐎𝐈𝐍 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋",
            url=CHANNEL_LINK,
            api_kwargs={
                "style": "success",
                "icon_custom_emoji_id": "5424818078833715060"
            }
        )]
    ])
    await update.message.reply_text(
        f'{ce("5424818078833715060", "📢")} <b>𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋</b>\n\n'
        f'{ce("5875008416132370818", "👇")} <b>𝐓𝐚𝐩 𝐭𝐡𝐞 𝐁𝐮𝐭𝐭𝐨𝐧 𝐁𝐞𝐥𝐨𝐰 𝐭𝐨 𝐉𝐨𝐢𝐧!</b>',
        reply_markup=kb,
        parse_mode="HTML",
        disable_web_page_preview=True
    )

async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑",
            url=ADMIN_USERNAME,
            api_kwargs={
                "style": "danger",
                "icon_custom_emoji_id": "5958376256788502078"
            }
        )]
    ])
    await update.message.reply_text(
        f'{ce("5443038326535759644", "💬")} <b>𝐂𝐎𝐍𝐓𝐀𝐂𝐓 {BRAND_NAME} 𝐎𝐖𝐍𝐄𝐑</b> {ce("5958376256788502078", "👑")}\n\n'
        f'{ce("5875008416132370818", "👇")} <b>𝐓𝐚𝐩 𝐭𝐡𝐞 𝐁𝐮𝐭𝐭𝐨𝐧 𝐁𝐞𝐥𝐨𝐰 𝐭𝐨 𝐂𝐨𝐧𝐭𝐚𝐜𝐭!</b>',
        reply_markup=kb,
        parse_mode="HTML",
        disable_web_page_preview=True
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return

    total_users = len(get_saved_users())
    start_count = get_next_count(START_COUNTER_FILE) - 1
    join_count = get_next_count(JOIN_COUNTER_FILE) - 1

    stats_text = (
        f'{ce("5231200819986047254", "📊")} <b>𝐁𝐎𝐓 𝐒𝐓𝐀𝐓𝐈𝐒𝐓𝐈𝐂𝐒</b> {ce("5231200819986047254", "📊")}\n\n'
        f'{ce("5942877472163892475", "👥")} Total Unique Users: <code>{total_users}</code>\n'
        f'{ce("5415655814079723871", "🚀")} Total /start Count: <code>{start_count}</code>\n'
        f'{ce("5424818078833715060", "📢")} Total Join Requests: <code>{join_count}</code>'
    )
    await update.message.reply_text(stats_text, parse_mode="HTML")

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return

    if not context.args:
        await update.message.reply_text(
            f'{ce("5447644880824181073", "⚠️")} Example: <code>/broadcast Hello!</code>',
            parse_mode="HTML"
        )
        return

    broadcast_text = " ".join(context.args)
    users = get_saved_users()
    success = 0
    failed = 0

    for uid in users:
        try:
            await context.bot.send_message(
                chat_id=uid,
                text=broadcast_text,
                parse_mode="HTML",
                disable_web_page_preview=True
            )
            success += 1
            await asyncio.sleep(0.02)
        except Exception:
            failed += 1

    await update.message.reply_text(
        f'{ce("5206607081334906820", "✅")} <b>𝐁𝐫𝐨𝐚𝐝𝐜𝐚𝐬𝐭 𝐂𝐨𝐦𝐩𝐥𝐞𝐭𝐞𝐝!</b>\n\n'
        f'{ce("5253742260054409879", "📨")} Success: <code>{success}</code>\n'
        f'{ce("5210952531676504517", "❌")} Failed: <code>{failed}</code>',
        parse_mode="HTML"
    )

async def forward_channel_posts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        message = update.channel_post or update.edited_channel_post
        if message and message.chat.id == BROADCAST_CHANNEL_ID:
            users = get_saved_users()
            for uid in users:
                try:
                    await context.bot.copy_message(
                        chat_id=uid,
                        from_chat_id=message.chat.id,
                        message_id=message.message_id
                    )
                    await asyncio.sleep(0.01)
                except Exception as ex:
                    print(f"Forward error to user {uid}: {ex}")
    except Exception as e:
        print(f"Channel forward handler error: {e}")

# Vercel Serverless Webhook Handler
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        try:
            json_data = json.loads(post_data.decode('utf-8'))

            async def process():
                application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

                try:
                    await application.bot.set_my_commands([
                        BotCommand("start", "𝐒𝐓𝐀𝐑𝐓 𝐓𝐇𝐄 𝐁𝐎𝐓"),
                        BotCommand("channel", "𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋"),
                        BotCommand("contact", "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑"),
                    ])
                except Exception as cmd_err:
                    print(f"Set commands error: {cmd_err}")

                application.add_handler(ChatJoinRequestHandler(handle_join_request))
                application.add_handler(CommandHandler("start", start_command))
                application.add_handler(CommandHandler("channel", channel_command))
                application.add_handler(CommandHandler("contact", contact_command))
                application.add_handler(CommandHandler("stats", stats_command))
                application.add_handler(CommandHandler("broadcast", broadcast_command))
                application.add_handler(
                    MessageHandler(
                        filters.UpdateType.CHANNEL_POST | filters.UpdateType.EDITED_CHANNEL_POST,
                        forward_channel_posts
                    )
                )

                async with application:
                    await application.process_update(
                        Update.de_json(json_data, application.bot)
                    )

            asyncio.run(process())

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'OK')
        except Exception as e:
            print(f"Webhook error: {e}")
            self.send_response(500)
            self.end_headers()

    def do_GET(self, *args, **kwargs):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(f"{BOT_NAME} Data Log Bot is active on Vercel!".encode('utf-8'))

import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing! Railway Variables-e BOT_TOKEN set korun.")

ADMIN_USERNAME = "sheikhtasin1320"
UPDATES_URL = "https://t.me/sheikhtasin1320"
PAYMENT_INFO = (
    "💳 <b>PAYMENT METHODS</b>\n\n"
    "🔹 <b>bKash (Send Money):</b> <code>01XXXXXXXXX</code>\n"
    "🔹 <b>Nagad (Send Money):</b> <code>01950173170</code>\n\n"
    "📌 পেমেন্ট করার পর <b>TrxID</b> এবং পছন্দের প্যাকেজের নাম লিখে "
    f"@{ADMIN_USERNAME}-কে মেসেজ দিন।"
)

bot = telebot.TeleBot(BOT_TOKEN)

PANELS = {
    "non_root": {
        "title": "🛡️ NON ROOT PANEL LIST",
        "items": {
            "drip_client": (
                "💎 DRIP CLIENT 💎",
                "1 Day - 30 Tk\n3 Days - 70 Tk\n7 Days - 140 Tk\n30 Days - 430 Tk",
            ),
            "drip_wire": (
                "💎 DRIP WIRE 💎",
                "6 Hours - 30 Tk\n24 Hours - 90 Tk\n7 Days - 340 Tk\n30 Days - 850 Tk",
            ),
        },
    },
    "root": {
        "title": "♻️ ROOT PANEL LIST",
        "items": {
            "angry_mod": (
                "💎 ANGRY MOD 💎",
                "1 Day - 70 Tk\n7 Days - 300 Tk\n30 Days - 800 Tk",
            ),
            "crack_master": (
                "💎 CRACK MASTER 💎",
                "1 Day - 50 Tk\n7 Days - 190 Tk\n30 Days - 450 Tk",
            ),
        },
    },
}


def start_text(user_id):
    return (
        "👋 <b>Welcome to ALVI ROOT SERVICES!</b>\n"
        "✨ 100% Trusted & Secure\n"
        "⚡ Fast & Smooth Delivery\n\n"
        f"🆔 Account: <code>{user_id}</code>\n"
        "💰 Balance: ৳0.00\n\n"
        "👇 নিচের বাটনগুলো থেকে অপশন বেছে নিন:"
    )


def start_markup(user_id):
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("💎 BUY KEY / SHOP", callback_data="shop"))
    kb.add(
        InlineKeyboardButton("💳 Payment Info", callback_data="payment"),
        InlineKeyboardButton("👤 Profile", callback_data=f"profile:{user_id}"),
    )
    kb.add(
        InlineKeyboardButton("📢 Updates", url=UPDATES_URL),
        InlineKeyboardButton(
            "🎧 Support", url=f"https://t.me/{ADMIN_USERNAME}"
        ),
    )
    return kb


def shop_markup():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("🛡️ NON ROOT PANEL", callback_data="cat:non_root"),
        InlineKeyboardButton("♻️ ROOT PANEL", callback_data="cat:root"),
        InlineKeyboardButton("« Back to Menu", callback_data="home"),
    )
    return kb


def category_markup(cat_key):
    kb = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(val[0], callback_data=f"item:{cat_key}:{item_key}")
        for item_key, val in PANELS[cat_key]["items"].items()
    ]
    kb.add(*buttons)
    kb.add(InlineKeyboardButton("« Back to Shop", callback_data="shop"))
    return kb


def price_markup(cat_key):
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(
            "📩 Contact Admin to Buy", url=f"https://t.me/{ADMIN_USERNAME}"
        ),
        InlineKeyboardButton("💳 Payment Info", callback_data="payment"),
        InlineKeyboardButton("« Back", callback_data=f"cat:{cat_key}"),
    )
    return kb


def back_home_markup():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("« Back to Menu", callback_data="home"))
    return kb


@bot.message_handler(commands=["start"])
def cmd_start(msg):
    bot.send_message(
        msg.chat.id,
        start_text(msg.from_user.id),
        parse_mode="HTML",
        reply_markup=start_markup(msg.from_user.id),
    )


@bot.callback_query_handler(func=lambda call: True)
def on_callback(call):
    data = call.data or ""
    chat_id = call.message.chat.id
    msg_id = call.message.message_id

    try:
        if data == "home":
            bot.edit_message_text(
                start_text(call.from_user.id),
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=start_markup(call.from_user.id),
            )
        elif data == "shop":
            bot.edit_message_text(
                "🎯 <b>SELECT YOUR PANEL TYPE</b>\nChoose a category below:",
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=shop_markup(),
            )
        elif data == "payment":
            bot.edit_message_text(
                PAYMENT_INFO,
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=back_home_markup(),
            )
        elif data.startswith("cat:"):
            cat_key = data.split(":", 1)[1]
            if cat_key in PANELS:
                title = PANELS[cat_key]["title"]
                bot.edit_message_text(
                    f"<b>{title}</b>\nChoose an item below:",
                    chat_id,
                    msg_id,
                    parse_mode="HTML",
                    reply_markup=category_markup(cat_key),
                )
        elif data.startswith("item:"):
            parts = data.split(":", 2)
            if len(parts) == 3:
                _, cat_key, item_key = parts
                if cat_key in PANELS and item_key in PANELS[cat_key]["items"]:
                    item_title, prices = PANELS[cat_key]["items"][item_key]
                    text = (
                        f"<b>{item_title}</b>\n\n"
                        f"<b>Price List:</b>\n{prices}\n\n"
                        "Tap below to buy:"
                    )
                    bot.edit_message_text(
                        text,
                        chat_id,
                        msg_id,
                        parse_mode="HTML",
                        reply_markup=price_markup(cat_key),
                    )
        elif data.startswith("profile:"):
            uid = data.split(":", 1)[1]
            bot.answer_callback_query(
                call.id, f"ID: {uid} | Balance: ৳0.00", show_alert=True
            )
            return

        bot.answer_callback_query(call.id)
    except Exception:
        bot.answer_callback_query(call.id)


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling(skip_pending=True)

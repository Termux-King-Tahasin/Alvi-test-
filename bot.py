import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing! Railway Variables-e BOT_TOKEN set korun.")

ADMIN_USERNAME = "sheikhtasin1320"
LATEST_FILES_URL = "https://t.me/sheikhtasin1320"
FEEDBACK_URL = "https://t.me/sheikhtasin1320"

BKASH_NUMBER = "01XXXXXXXXX"
NAGAD_NUMBER = "01950173170"

bot = telebot.TeleBot(BOT_TOKEN)

ROOT_SERVICES = {
    "bootloader_root": (
        "🔓 Bootloader Unlock & Root",
        "• Bootloader Unlock Assistance\n"
        "• Magisk / KernelSU Setup Guidance\n"
        "• SafetyNet / Play Integrity Tips\n\n"
        "💰 Charge: Contact Admin for device model & price",
    ),
    "unbrick_fix": (
        "🛠️ Unbrick & Firmware Support",
        "• Softbrick / Bootloop Recovery\n"
        "• Stock / Custom ROM Guidance\n"
        "• Flashing & Driver Help\n\n"
        "💰 Charge: Contact Admin for device model & price",
    ),
}

FF_PANELS = {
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
            "dolphin": (
                "🐬 DOLPHIN",
                "• 7 Days - 500 TK\n• 15 Days - 900 TK\n• 31 Days - 1500 TK",
            ),
        },
    },
}


def start_text():
    return (
        "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n"
        "🛡️ 100% Trusted & Secure\n"
        "⚡ Instant Auto Delivery\n"
        "🎧 24/7 Support Available\n\n"
        "Please select a service from below:"
    )


def payment_text():
    return (
        "💳 <b>PAYMENT METHODS</b>\n\n"
        f"🔹 <b>bKash (Send Money):</b> <code>{BKASH_NUMBER}</code>\n"
        f"🔹 <b>Nagad (Send Money):</b> <code>{NAGAD_NUMBER}</code>\n\n"
        "📌 পেমেন্ট করার পর <b>TrxID</b> এবং পছন্দের প্যাকেজের নাম লিখে "
        f"@{ADMIN_USERNAME}-কে মেসেজ দিন।"
    )


def start_markup():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("📱 ROOT ANY PHONE", callback_data="root_menu"),
        InlineKeyboardButton("💎 FF PANEL SHOP", callback_data="ff_shop"),
    )
    kb.add(
        InlineKeyboardButton("💳 Payment Info", callback_data="payment:home"),
        InlineKeyboardButton("👤 PROFILE", callback_data="profile"),
    )
    kb.add(
        InlineKeyboardButton("📂 Latest Files", url=LATEST_FILES_URL),
        InlineKeyboardButton("💬 Live Chat", url=f"https://t.me/{ADMIN_USERNAME}"),
    )
    kb.add(
        InlineKeyboardButton("💬 ROOT FEEDBACK", url=FEEDBACK_URL),
    )
    kb.add(
        InlineKeyboardButton("🆘 SUPPORT", url=f"https://t.me/{ADMIN_USERNAME}"),
    )
    return kb


def root_menu_markup():
    kb = InlineKeyboardMarkup(row_width=1)
    for key, val in ROOT_SERVICES.items():
        kb.add(InlineKeyboardButton(val[0], callback_data=f"root_item:{key}"))
    kb.add(InlineKeyboardButton("« Back to Menu", callback_data="home"))
    return kb


def root_detail_markup():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("📩 Contact Admin to Buy", url=f"https://t.me/{ADMIN_USERNAME}"),
        InlineKeyboardButton("💳 Payment Info", callback_data="payment:root_menu"),
        InlineKeyboardButton("« Back", callback_data="root_menu"),
    )
    return kb


def ff_shop_markup():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("🛡️ NON ROOT PANEL", callback_data="ff_cat:non_root"),
        InlineKeyboardButton("♻️ ROOT PANEL", callback_data="ff_cat:root"),
        InlineKeyboardButton("« Back to Menu", callback_data="home"),
    )
    return kb


def ff_category_markup(cat_key):
    kb = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(val[0], callback_data=f"ff_item:{cat_key}:{item_key}")
        for item_key, val in FF_PANELS[cat_key]["items"].items()
    ]
    kb.add(*buttons)
    kb.add(InlineKeyboardButton("« Back to Shop", callback_data="ff_shop"))
    return kb


def ff_price_markup(cat_key, item_key):
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("📩 Contact Admin to Buy", url=f"https://t.me/{ADMIN_USERNAME}"),
        InlineKeyboardButton("💳 Payment Info", callback_data=f"payment:ff_item:{cat_key}:{item_key}"),
        InlineKeyboardButton("« Back", callback_data=f"ff_cat:{cat_key}"),
    )
    return kb


def payment_back_markup(back_target):
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("📩 Contact Admin After Payment", url=f"https://t.me/{ADMIN_USERNAME}"),
        InlineKeyboardButton("« Back", callback_data=back_target),
    )
    return kb


def profile_text(user):
    full_name = user.first_name or "User"
    if user.last_name:
        full_name += f" {user.last_name}"
    username_str = f"@{user.username}" if user.username else "Not set"
    return (
        "👤 <b>USER PROFILE</b>\n\n"
        f"• Name: <b>{full_name}</b>\n"
        f"• Username: {username_str}\n"
        f"• User ID: <code>{user.id}</code>\n"
        "• Balance: ৳0.00"
    )


def back_home_markup():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("« Back to Menu", callback_data="home"))
    return kb


@bot.message_handler(commands=["start"])
def cmd_start(msg):
    bot.send_message(
        msg.chat.id,
        start_text(),
        parse_mode="HTML",
        reply_markup=start_markup(),
    )


@bot.callback_query_handler(func=lambda call: True)
def on_callback(call):
    data = call.data or ""
    chat_id = call.message.chat.id
    msg_id = call.message.message_id

    try:
        if data == "home":
            bot.edit_message_text(
                start_text(),
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=start_markup(),
            )
        elif data.startswith("payment:"):
            back_target = data.split(":", 1)[1]
            bot.edit_message_text(
                payment_text(),
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=payment_back_markup(back_target),
            )
        elif data == "root_menu":
            bot.edit_message_text(
                "📱 <b>ROOT ANY PHONE SERVICES</b>\nChoose an option below:",
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=root_menu_markup(),
            )
        elif data.startswith("root_item:"):
            key = data.split(":", 1)[1]
            if key in ROOT_SERVICES:
                title, desc = ROOT_SERVICES[key]
                bot.edit_message_text(
                    f"<b>{title}</b>\n\n{desc}",
                    chat_id,
                    msg_id,
                    parse_mode="HTML",
                    reply_markup=root_detail_markup(),
                )
        elif data == "ff_shop":
            bot.edit_message_text(
                "💎 <b>FF PANEL SHOP</b>\nSelect a panel category:",
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=ff_shop_markup(),
            )
        elif data.startswith("ff_cat:"):
            cat_key = data.split(":", 1)[1]
            if cat_key in FF_PANELS:
                title = FF_PANELS[cat_key]["title"]
                bot.edit_message_text(
                    f"<b>{title}</b>\nChoose an item below:",
                    chat_id,
                    msg_id,
                    parse_mode="HTML",
                    reply_markup=ff_category_markup(cat_key),
                )
        elif data.startswith("ff_item:"):
            parts = data.split(":", 2)
            if len(parts) == 3:
                _, cat_key, item_key = parts
                if cat_key in FF_PANELS and item_key in FF_PANELS[cat_key]["items"]:
                    item_title, prices = FF_PANELS[cat_key]["items"][item_key]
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
                        reply_markup=ff_price_markup(cat_key, item_key),
                    )
        elif data == "profile":
            bot.edit_message_text(
                profile_text(call.from_user),
                chat_id,
                msg_id,
                parse_mode="HTML",
                reply_markup=back_home_markup(),
            )

        bot.answer_callback_query(call.id)
    except Exception:
        bot.answer_callback_query(call.id)


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling(skip_pending=True)

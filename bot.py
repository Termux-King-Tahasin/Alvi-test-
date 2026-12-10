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
        InlineKeyboardButton(
            "📩 Contact Admin to Buy", url=f"

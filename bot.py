import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing! Railway Variables-e BOT_TOKEN set korun.")

ADMIN_USERNAME = "sheikhtasin1320"
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "0").strip() or "0")

LATEST_FILES_URL = "https://t.me/sheikhtasin1320"
FEEDBACK_URL = "https://t.me/sheikhtasin1320"
SUPPORT_URL = "https://t.me/" + ADMIN_USERNAME

BKASH_NUMBER = "01XXXXXXXXX"
NAGAD_NUMBER = "01950173170"

PROMO_CODES = {"ALVI10": 10, "SAVE50": 50}

bot = telebot.TeleBot(BOT_TOKEN)
USER_STATES = {}

ROOT_SERVICES = {
    "bootloader_root": {
        "title": "🔓 Bootloader Unlock & Root",
        "status": "🟢 Active",
        "desc": "• Bootloader Unlock\n• Magisk / KernelSU Setup\n💰 Charge: Contact Admin",
    },
    "unbrick_fix": {
        "title": "🛠️ Unbrick & Firmware Support",
        "status": "🟢 Active",
        "desc": "• Unbrick & ROM Guidance\n• Flashing Help\n💰 Charge: Contact Admin",
    },
}

FF_PANELS = {
    "non_root": {
        "title": "🛡️ NON ROOT PANEL LIST",
        "items": {
            "drip_client": {
                "name": "💎 DRIP CLIENT 💎",
                "status": "🟢 In Stock",
                "packages": {"1 Day": 30, "3 Days": 70, "7 Days": 140, "30 Days": 430},
            },
            "drip_wire": {
                "name": "💎 DRIP WIRE 💎",
                "status": "🟡 High Demand",
                "packages": {"6 Hours": 30, "24 Hours": 90, "7 Days": 340, "30 Days": 850},
            },
        },
    },
    "root": {
        "title": "♻️ ROOT PANEL LIST",
        "items": {
            "angry_mod": {
                "name": "💎 ANGRY MOD 💎",
                "status": "🟢 In Stock",
                "packages": {"1 Day": 70, "7 Days": 300, "30 Days": 800},
            },
            "crack_master": {
                "name": "💎 CRACK MASTER 💎",
                "status": "🟢 In Stock",
                "packages": {"1 Day": 50, "7 Days": 190, "30 Days": 450},
            },
            "dolphin": {
                "name": "🐬 DOLPHIN",
                "status": "🟢 In Stock",
                "packages": {"7 Days": 500, "15 Days": 900, "31 Days": 1500},
            },
        },
    },
}


def format_packages(packages_dict):
    return "\n".join([f"• {k} - {v} TK" for k, v in packages_dict.items()])


def calculate_discount(price, promo_code):
    code = (promo_code or "").strip().upper()
    if code not in PROMO_CODES:
        return price, None
    val = PROMO_CODES[code]
    if code == "SAVE50":
        return max(0, price - val), f"{code} (-{val} TK)"
    return max(0, round(price * (100 - val) / 100)), f"{code} (-{val}%)"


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
        f"🔹 <b>bKash:</b> <code>{BKASH_NUMBER}</code>\n"
        f"🔹 <b>Nagad:</b> <code>{NAGAD_NUMBER}</code>\n\n"
        f"📌 পেমেন্ট করে <b>TrxID</b> দিয়ে অর্ডার করুন বা @{ADMIN_USERNAME}-কে বলুন।"
    )


def stock_radar_text():
    lines = ["📊 <b>LIVE STOCK & STATUS RADAR</b>\n"]
    for _, cat_data in FF_PANELS.items():
        lines.append(f"<b>{cat_data['title']}</b>")
        for _, item in cat_data["items"].items():
            lines.append(f"  {item['name']} — <b>{item['status']}</b>")
        lines.append("")
    lines.append("<b>📱 ROOT SERVICES</b>")
    for _, srv in ROOT_SERVICES.items():
        lines.append(f"  {srv['title']} — <b>{srv['status']}</b>")
    return "\n".join(lines)


def start_markup():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("📱 ROOT ANY PHONE", callback_data="root_menu"),
        InlineKeyboardButton("💎 FF PANEL SHOP", callback_data="ff_shop"),
    )
    kb.add(
        InlineKeyboardButton("📊 Live Stock", callback_data="stock_radar"),
        InlineKeyboardButton("💳 Payment Info", callback_data="

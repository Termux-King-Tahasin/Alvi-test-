import os, time, json, urllib.request, telebot

AGENT_TOKEN = os.getenv("AGENT_BOT_TOKEN", "").strip()
if not AGENT_TOKEN:
    raise ValueError("AGENT_BOT_TOKEN missing! Railway Variables-e AGENT_BOT_TOKEN set korun.")

GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
AGENT_NAME = "Alvi Support Agent"
ADMIN_USER = "sheikhtasin1320"
NAGAD = "01950173170"
BKASH = "01XXXXXXXXX"

bot = telebot.TeleBot(AGENT_TOKEN)
BOT_INFO = bot.get_me()

STOCK_TEXT = (
    "🛡️ <b>Non-Root Panel:</b>\n"
    "• <b>DRIP CLIENT</b> (🟢 In Stock) — 1d 30 TK, 3d 70 TK, 7d 140 TK, 30d 430 TK\n"
    "• <b>DRIP WIRE</b> (🟡 High Demand) — 6h 30 TK, 24h 90 TK, 7d 340 TK, 30d 850 TK\n\n"
    "♻️ <b>Root Panel:</b>\n"
    "• <b>ANGRY MOD</b> (🟢 In Stock) — 1d 70 TK, 7d 300 TK, 30d 800 TK\n"
    "• <b>CRACK MASTER</b> (🟢 In Stock) — 1d 50 TK, 7d 190 TK, 30d 450 TK\n"
    "• <b>DOLPHIN</b> (🟢 In Stock) — 7d 500 TK, 15d 900 TK, 31d 1500 TK\n\n"
    "📱 <b>Root & Unbrick Service</b> (🟢 Active)"
)

ORDER_GUIDE = (
    "স্যার, অর্ডার করার নিয়ম:\n"
    f"1️⃣ Nagad: <code>{NAGAD}</code> বা bKash: <code>{BKASH}</code> নম্বরে Send Money করুন।\n"
    "2️⃣ প্রোমো কোড থাকলে <code>ALVI10</code> (10% ছাড়) বা <code>SAVE50</code> (50 TK ছাড়) ব্যবহার করুন।\n"
    f"3️⃣ প্যানেলের নাম, প্যাকেজ, UID/Device এবং TrxID লিখে @{ADMIN_USER}-কে পাঠান বা মেইন বটে অর্ডার করুন।\n\n"
    "স্যার, আপনি কি নিতে চান?"
)


def generate_reply(user_text):
    low = (user_text or "").lower().strip()

    if any(w in low for w in ["hi", "hello", "hey", "সালাম", "assalamu", "আসসালামু", "ki ki", "কি কি", "stock", "স্টক", "ache", "আছে"]):
        return (
            f"আসসালামু আলাইকুম স্যার! <b>{AGENT_NAME}</b> (ALVI ROOT SERVICE) থেকে বলছি।\n\n"
            f"বর্তমানে আমাদের স্টকে যা যা আছে:\n{STOCK_TEXT}\n\n"
            "স্যার, আপনি কি নিতে চান?"
        )

    if any(w in low for w in ["kivabe", "কিভাবে", "order", "অর্ডার", "buy", "কিনব", "নিব"]):
        return ORDER_GUIDE

    if any(w in low for w in ["admin", "অ্যাডমিন", "মানুষ", "human", "custom", "কাস্টম", "problem", "সমস্যা"]):
        return (
            f"স্যার, বিশেষ বা কাস্টম বিষয়ে সরাসরি অ্যাডমিন @{ADMIN_USER} আপনাকে সাহায্য করবেন।\n\n"
            f"{STOCK_TEXT}\n\nস্যার, আপনি কি নিতে চান?"
        )

    if GEMINI_KEY:
        try:
            prompt = (
                f"You are {AGENT_NAME} for ALVI ROOT SERVICE. "
                "Always address the user politely as 'স্যার' (Sir). "
                "Be helpful, clear, and concise in Bangla/English. "
                f"Payment: Nagad {NAGAD}, bKash {BKASH}. Promos: ALVI10 (10%), SAVE50 (50 TK). Admin: @{ADMIN_USER}.\n"
                f"Stock:\n{STOCK_TEXT}\n\nUser says: {user_text}"
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                txt = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                if txt:
                    return txt
        except Exception:
            pass

    for name, info in [
        ("DRIP CLIENT", "1d 30 TK, 3d 70 TK, 7d 140 TK, 30d 430 TK (🟢 In Stock)"),
        ("DRIP WIRE", "6h 30 TK, 24h 90 TK, 7d 340 TK, 30d 850 TK (🟡 High Demand)"),
        ("ANGRY MOD", "1d 70 TK, 7d 300 TK, 30d 800 TK (🟢 In Stock)"),
        ("CRACK MASTER", "1d 50 TK, 7d 190 TK, 30d 450 TK (🟢 In Stock)"),
        ("DOLPHIN", "7d 500 TK, 15d 900 TK, 31d 1500 TK (🟢 In Stock)"),
    ]:
        if name.lower() in low or any(p in low for p in name.lower().split()):
            return (
                f"স্যার, <b>{name}</b> এর তথ্য:\n• প্যাকেজ/দাম: {info}\n"
                f"• পেমেন্ট: Nagad <code>{NAGAD}</code> / bKash <code>{BKASH}</code>\n\n"
                "স্যার, আপনি কি নিতে চান?"
            )

    if any(w in low for w in ["nagad", "bkash", "payment", "পেমেন্ট", "নগদ", "বিকাশ"]):
        return (
            f"স্যার, আমাদের পেমেন্ট নম্বর:\n• Nagad: <code>{NAGAD}</code>\n• bKash: <code>{BKASH}</code>\n\n"
            f"{STOCK_TEXT}\n\nস্যার, আপনি কি নিতে চান?"
        )

    return (
        "স্যার, আপনার মেসেজটি পেয়েছি।\n\n"
        f"{STOCK_TEXT}\n\nস্যার, আপনি কি নিতে চান?"
    )


def should_respond_in_group(m):
    txt = (m.text or "").strip()
    if not txt:
        return False
    mentioned = f"@{BOT_INFO.username}".lower() in txt.lower() if BOT_INFO.username else False
    replied_to_bot = (
        m.reply_to_message is not None
        and m.reply_to_message.from_user is not None
        and m.reply_to_message.from_user.id == BOT_INFO.id
    )
    triggers = [
        "hi", "hello", "hey", "সালাম", "assalamu", "আসসালামু",
        "price", "দাম", "stock", "স্টক", "ki ki", "কি কি", "ache", "আছে",
        "panel", "প্যানেল", "root", "রুট", "dolphin", "ডলফিন",
        "nagad", "bkash", "payment", "পেমেন্ট", "নগদ", "বিকাশ",
        "kivabe", "কিভাবে", "order", "অর্ডার", "buy", "কিনব", "?"
    ]
    return mentioned or replied_to_bot or any(w in txt.lower() for w in triggers)


@bot.message_handler(content_types=["new_chat_members"])
def on_new_member(m):
    for member in m.new_chat_members or []:
        if member.id == BOT_INFO.id:
            continue
        name = member.first_name or "স্যার"
        bot.reply_to(
            m,
            f"আসসালামু আলাইকুম {name} স্যার! <b>{AGENT_NAME}</b> (ALVI ROOT SERVICE) গ্রুপে আপনাকে স্বাগতম।\n\n"
            f"{STOCK_TEXT}\n\nস্যার, আপনি কি নিতে চান?",
            parse_mode="HTML",
        )


@bot.message_handler(commands=["start", "help"])
def cmd_start(m):
    bot.reply_to(
        m,
        f"আসসালামু আলাইকুম স্যার! আমি <b>{AGENT_NAME}</b> (ALVI ROOT SERVICE)।\n\n"
        f"{STOCK_TEXT}\n\nস্যার, আপনি কি নিতে চান?",
        parse_mode="HTML",
    )


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_text(m):
    if m.chat.type == "private":
        bot.reply_to(m, generate_reply(m.text), parse_mode="HTML")
    elif should_respond_in_group(m):
        cleaned = m.text.replace(f"@{BOT_INFO.username}", "").strip() if BOT_INFO.username else m.text
        bot.reply_to(m, generate_reply(cleaned or m.text), parse_mode="HTML")


if __name__ == "__main__":
    print(f"{AGENT_NAME} is running...")
    try:
        bot.delete_webhook(drop_pending_updates=True)
    except Exception:
        pass
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=25)
        except Exception as e:
            if "409" in str(e):
                time.sleep(5)
            else:
                time.sleep(3)

import os
import time
import json
import urllib.request
import telebot
from telebot.types import InlineKeyboardMarkup as MK, InlineKeyboardButton as BTN

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing!")

ADMIN_USER = "sheikhtasin1320"
ADMIN_ID = int(os.getenv("ADMIN_ID", os.getenv("ADMIN_CHAT_ID", "0")).strip() or "0")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()

BKASH = "01XXXXXXXXX"
NAGAD = "01950173170"
URL_ADMIN = "https://t.me/" + ADMIN_USER
DATA_FILE = "bot_data.json"

DEFAULT_STOCK = {
    "non_root": [
        ["drip_client", "DRIP CLIENT", "🟢 In Stock", "1d 30 TK, 3d 70 TK, 7d 140 TK, 30d 430 TK"],
        ["drip_wire", "DRIP WIRE", "🟡 High Demand", "6h 30 TK, 24h 90 TK, 7d 340 TK, 30d 850 TK"],
    ],
    "root": [
        ["angry_mod", "ANGRY MOD", "🟢 In Stock", "1d 70 TK, 7d 300 TK, 30d 800 TK"],
        ["crack_master", "CRACK MASTER", "🟢 In Stock", "1d 50 TK, 7d 190 TK, 30d 450 TK"],
        ["dolphin", "DOLPHIN", "🟢 In Stock", "7d 500 TK, 15d 900 TK, 31d 1500 TK"],
    ],
    "root_srv": [
        ["boot", "Bootloader Unlock, Root & Unbrick", "🟢 Active", "Device model & Android version অনুযায়ী চার্জ"],
    ],
}

DEFAULT_PROMOS = {
    "ALVI10": {"type": "pct", "val": 10},
    "SAVE50": {"type": "flat", "val": 50},
}


def load_data():
    base = {
        "stock": json.loads(json.dumps(DEFAULT_STOCK)),
        "promos": json.loads(json.dumps(DEFAULT_PROMOS)),
        "users": [],
        "blocked": [],
        "orders": {},
    }
    if not os.path.exists(DATA_FILE):
        save_data(base)
        return base
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        for k, v in base.items():
            if k not in raw or type(raw[k]) is not type(v):
                raw[k] = v
        return raw
    except Exception:
        return base


def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        notify_admin_error(f"save_data failed: {e}")


DB = load_data()
STATES = {}
CHAT_MODES = set()
CHAT_HISTORY = {}
PENDING_DELIVERY = {}


def notify_admin_error(msg):
    if ADMIN_ID:
        try:
            bot.send_message(ADMIN_ID, f"⚠️ <b>Bot Alert</b>\n<code>{str(msg)[:800]}</code>", parse_mode="HTML")
        except Exception:
            pass


def track_user(uid):
    if uid and uid not in DB["users"]:
        DB["users"].append(uid)
        save_data(DB)


def is_blocked(uid):
    return uid in DB["blocked"]


bot = telebot.TeleBot(BOT_TOKEN)


def build_stock_summary():
    st_data = DB["stock"]
    lines = ["বর্তমানে আমাদের স্টকে যা যা আছে:\n"]
    lines.append("🛡️ <b>Non-Root Panel:</b>")
    for _, name, st, pr in st_data["non_root"]:
        lines.append(f"• <b>{name}</b> ({st}) — {pr}")
    lines.append("\n♻️ <b>Root Panel:</b>")
    for _, name, st, pr in st_data["root"]:
        lines.append(f"• <b>{name}</b> ({st}) — {pr}")
    lines.append("\n📱 <b>Root Service:</b>")
    for _, name, st, pr in st_data["root_srv"]:
        lines.append(f"• <b>{name}</b> ({st}) — {pr}")
    lines.append("\nস্যার, আপনি কি নিতে চান?")
    return "\n".join(lines)


def push_history(uid, role, text):
    hist = CHAT_HISTORY.setdefault(uid, [])
    hist.append(f"{role}: {text}")
    if len(hist) > 8:
        CHAT_HISTORY[uid] = hist[-8:]


def ask_ai_agent(uid, user_msg):
    low = (user_msg or "").lower().strip()
    stock_txt = build_stock_summary()
    push_history(uid, "Customer", user_msg)

    if any(w in low for w in ["hi", "hello", "hey", "সালাম", "assalamu", "আসসালামু", "ki ki", "কি কি", "stock", "স্টক", "ache", "আছে", "menu", "মেনু"]):
        ans = f"আসসালামু আলাইকুম স্যার! <b>ALVI ROOT SERVICE</b>-এ স্বাগতম।\n\n{stock_txt}"
        push_history(uid, "Assistant", ans)
        return ans

    if GEMINI_KEY:
        try:
            history_block = "\n".join(CHAT_HISTORY.get(uid, [])[:-1])
            promo_list = ", ".join(DB["promos"].keys()) or "None"
            prompt = (
                "You are a polite AI sales agent for ALVI ROOT SERVICE. "
                "Always address the customer respectfully as 'স্যার' (Sir). "
                "Reply in clear Bengali (or matching user language) concisely and helpfully. "
                "Mention available stock/prices accurately and end with 'স্যার, আপনি কি নিতে চান?' when relevant. "
                f"Payment numbers: Nagad {NAGAD}, bKash {BKASH}. Active promos: {promo_list}.\n"
                f"Current Stock:\n{stock_txt}\n\n"
                f"Recent conversation:\n{history_block}\n\n"
                f"Customer message: {user_msg}"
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
                    push_history(uid, "Assistant", txt)
                    return txt
        except Exception as e:
            notify_admin_error(f"Gemini error: {e}")

    for cat in ("non_root", "root", "root_srv"):
        for _, name, st, pr in DB["stock"][cat]:
            if name.lower() in low or any(part in low for part in name.lower().split()):
                ans = (
                    f"স্যার, <b>{name}</b> ({st}) এর তথ্য:\n"
                    f"• প্যাকেজ/দাম: {pr}\n"
                    f"• পেমেন্ট: Nagad <code>{NAGAD}</code> / bKash <code>{BKASH}</code>\n\n"
                    "স্যার, আপনি কি নিতে চান? (নিলে কোন প্যাকেজ লাগবে বলুন)"
                )
                push_history(uid, "Assistant", ans)
                return ans

    if any(w in low for w in ["nagad", "bkash", "payment", "পেমেন্ট", "নগদ", "বিকাশ"]):
        ans = (
            f"স্যার, আমাদের পেমেন্ট নম্বর:\n"
            f"• Nagad: <code>{NAGAD}</code>\n"
            f"• bKash: <code>{BKASH}</code>\n\n"
            f"{stock_txt}"
        )
        push_history(uid, "Assistant", ans)
        return ans

    ans = f"স্যার, আপনার মেসেজটি বুঝেছি।\n\n{stock_txt}"
    push_history(uid, "Assistant", ans)
    return ans


def disc(price, code):
    c = (code or "").strip().upper()
    if not c or c not in DB["promos"]:
        return price, "None"
    p = DB["promos"][c]
    if p["type"] == "flat":
        val = int(p["val"])
        return max(0, price - val), f"{c} (-{val} TK)"
    pct = int(p["val"])
    return max(0, round(price * (100 - pct) / 100)), f"{c} (-{pct}%)"


def home_kb():
    kb = MK(row_width=2)
    kb.add(BTN("📱 ROOT SERVICE", callback_data="root_srv"), BTN("💎 FF PANEL SHOP", callback_data="shop"))
    kb.add(BTN("📊 Live Stock", callback_data="stock"), BTN("💳 Payment Info", callback_data="pay:home"))
    kb.add(BTN("📂 Latest Files", url=URL_ADMIN), BTN("💬 Live Chat", callback_data="ai_chat"))
    kb.add(BTN("💬 ROOT FEEDBACK", url=URL_ADMIN), BTN("👤 PROFILE", callback_data="prof"))
    kb.add(BTN("🆘 SUPPORT", url=URL_ADMIN))
    return kb


def back_kb(cb="home"):
    return MK().add(BTN("« Back", callback_data=cb))


def ai_chat_kb():
    kb = MK(row_width=1)
    kb.add(BTN("💎 Go to Shop & Order", callback_data="shop"))
    kb.add(BTN("📩 Talk to Human Admin", url=URL_ADMIN))
    kb.add(BTN("❌ Exit Live Chat", callback_data="home"))
    return kb


def is_admin(uid):
    return bool(ADMIN_ID and uid == ADMIN_ID)


@bot.message_handler(commands=["start"])
def on_start(m):
    uid = m.from_user.id
    if is_blocked(uid):
        return
    track_user(uid)
    STATES.pop(uid, None)
    CHAT_MODES.discard(uid)
    txt = (
        "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n"
        "🛡️ 100% Trusted & Secure\n"
        "⚡ Instant Auto Delivery\n"
        "🎧 24/7 Support Available\n\n"
        "Select a service:"
    )
    bot.send_message(m.chat.id, txt, parse_mode="HTML", reply_markup=home_kb())


@bot.message_handler(commands=["setstock"])
def on_setstock(m):
    if not is_admin(m.from_user.id):
        return
    p = (m.text or "").split(maxsplit=2)
    if len(p) < 3:
        bot.reply_to(m, "Use: <code>/setstock dolphin Out of Stock</code>", parse_mode="HTML")
        return
    k, st = p[1].strip().lower(), p[2].strip()
    ok = False
    for cat in ("non_root", "root", "root_srv"):
        for item in DB["stock"][cat]:
            if item[0].lower() == k:
                item[2] = st
                ok = True
    if ok:
        save_data(DB)
    bot.reply_to(m, f"✅ <b>{k}</b> -> <b>{st}</b>" if ok else "❌ Key not found.", parse_mode="HTML")


@bot.message_handler(commands=["addpromo"])
def on_addpromo(m):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 3:
        bot.reply_to(m, "Use:\n<code>/addpromo VIP20 20</code> (20% off)\n<code>/addpromo FLAT100 100TK</code> (100 TK off)", parse_mode="HTML")
        return
    code = parts[1].strip().upper()
    raw_val = parts[2].strip().upper()
    if raw_val.endswith("TK"):
        try:
            val = int(raw_val[:-2])
            DB["promos"][code] = {"type": "flat", "val": val}
        except ValueError:
            bot.reply_to(m, "❌ Invalid amount.")
            return
    else:
        try:
            val = int(raw_val.rstrip("%"))
            DB["promos"][code] = {"type": "pct", "val": val}
        except ValueError:
            bot.reply_to(m, "❌ Invalid percentage.")
            return
    save_data(DB)
    bot.reply_to(m, f"✅ Promo <code>{code}</code> saved!", parse_mode="HTML")


@bot.message_handler(commands=["delpromo"])
def on_delpromo(m):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 2:
        bot.reply_to(m, "Use: <code>/delpromo CODE</code>", parse_mode="HTML")
        return
    code = parts[1].strip().upper()
    if code in DB["promos"]:
        del DB["promos"][code]
        save_data(DB)
        bot.reply_to(m, f"🗑️ Promo <code>{code}</code> removed.", parse_mode="HTML")
    else:
        bot.reply_to(m, "❌ Promo not found.")


@bot.message_handler(commands=["promos"])
def on_promos(m):
    if not is_admin(m.from_user.id):
        return
    if not DB["promos"]:
        bot.reply_to(m, "No active promo codes.")
        return
    lines = ["🎟️ <b>Active Promos:</b>"]
    for code, info in DB["promos"].items():
        suffix = f"{info['val']} TK" if info["type"] == "flat" else f"{info['val']}%"
        lines.append(f"• <code>{code}</code> — {suffix}")
    bot.reply_to(m, "\n".join(lines), parse_mode="HTML")


@bot.message_handler(commands=["block"])
def on_block(m):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(m, "Use: <code>/block 123456789</code>", parse_mode="HTML")
        return
    target = int(parts[1])
    if target not in DB["blocked"]:
        DB["blocked"].append(target)
        save_data(DB)
    bot.reply_to(m, f"🚫 Blocked user <code>{target}</code>.", parse_mode="HTML")


@bot.message_handler(commands=["unblock"])
def on_unblock(m):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(m, "Use: <code>/unblock 123456789</code>", parse_mode="HTML")
        return
    target = int(parts[1])
    if target in DB["blocked"]:
        DB["blocked"].remove(target)
        save_data(DB)
    bot.reply_to(m, f"✅ Unblocked user <code>{target}</code>.", parse_mode="HTML")


@bot.message_handler(commands=["orders"])
def on_orders(m):
    if not is_admin(m.from_user.id):
        return
    orders = list(DB["orders"].values())[-8:]
    if not orders:
        bot.reply_to(m, "No orders recorded yet.")
        return
    lines = ["📦 <b>Recent Orders:</b>"]
    for o in reversed(orders):
        lines.append(
            f"• <code>#{o['oid']}</code> | {o['item']} ({o['pkg']}) | {o['amount']} TK | <b>{o['status']}</b>"
        )
    bot.reply_to(m, "\n".join(lines), parse_mode="HTML")


@bot.message_handler(commands=["broadcast"])
def on_broadcast(m):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        bot.reply_to(m, "Use: <code>/broadcast নতুন স্টক চলে এসেছে!</code>", parse_mode="HTML")
        return
    msg_txt = parts[1].strip()
    sent, failed = 0, 0
    for uid in list(DB["users"]):
        if is_blocked(uid):
            continue
        try:
            bot.send_message(uid, f"📢 <b>ANNOUNCEMENT</b>\n\n{msg_txt}", parse_mode="HTML")
            sent += 1
            time.sleep(0.05)
        except Exception:
            failed += 1
    bot.reply_to(m, f"✅ Broadcast done. Sent: <b>{sent}</b> | Failed: <b>{failed}</b>", parse_mode="HTML")


@bot.message_handler(content_types

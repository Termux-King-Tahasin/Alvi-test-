import os, time, json, urllib.request, telebot
from telebot.types import InlineKeyboardMarkup as MK, InlineKeyboardButton as BTN

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing!")

ADMIN_USER = "sheikhtasin1320"
ADMIN_ID = int(os.getenv("ADMIN_ID", os.getenv("ADMIN_CHAT_ID", "0")).strip() or "0")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
BKASH, NAGAD = "01XXXXXXXXX", "01950173170"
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
DEFAULT_PROMOS = {"ALVI10": {"type": "pct", "val": 10}, "SAVE50": {"type": "flat", "val": 50}}


def load_data():
    base = {"stock": json.loads(json.dumps(DEFAULT_STOCK)), "promos": json.loads(json.dumps(DEFAULT_PROMOS)), "users": [], "blocked": [], "orders": {}}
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
STATES, CHAT_MODES, CHAT_HISTORY, PENDING_DELIVERY = {}, set(), {}, {}
bot = telebot.TeleBot(BOT_TOKEN)


def is_admin(uid):
    return bool(ADMIN_ID and uid == ADMIN_ID)


def is_blocked(uid):
    return uid in DB["blocked"]


def track_user(uid):
    if uid and uid not in DB["users"]:
        DB["users"].append(uid)
        save_data(DB)


def notify_admin_error(msg):
    if ADMIN_ID:
        try:
            bot.send_message(ADMIN_ID, f"⚠️ <b>Bot Alert</b>\n<code>{str(msg)[:800]}</code>", parse_mode="HTML")
        except Exception:
            pass


def build_stock_summary():
    d = DB["stock"]
    out = ["বর্তমানে আমাদের স্টকে যা যা আছে:\n", "🛡️ <b>Non-Root Panel:</b>"]
    out += [f"• <b>{n}</b> ({s}) — {p}" for _, n, s, p in d["non_root"]]
    out.append("\n♻️ <b>Root Panel:</b>")
    out += [f"• <b>{n}</b> ({s}) — {p}" for _, n, s, p in d["root"]]
    out.append("\n📱 <b>Root Service:</b>")
    out += [f"• <b>{n}</b> ({s}) — {p}" for _, n, s, p in d["root_srv"]]
    out.append("\nস্যার, আপনি কি নিতে চান?")
    return "\n".join(out)


def push_history(uid, role, text):
    h = CHAT_HISTORY.setdefault(uid, [])
    h.append(f"{role}: {text}")
    if len(h) > 8:
        CHAT_HISTORY[uid] = h[-8:]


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
            hist = "\n".join(CHAT_HISTORY.get(uid, [])[:-1])
            promos = ", ".join(DB["promos"].keys()) or "None"
            prompt = (
                "You are a polite AI sales agent for ALVI ROOT SERVICE. Address customer as 'স্যার'. "
                "Reply clearly in Bengali concisely. Mention stock/prices accurately and end with 'স্যার, আপনি কি নিতে চান?' when relevant. "
                f"Nagad {NAGAD}, bKash {BKASH}. Promos: {promos}.\nStock:\n{stock_txt}\n\nHistory:\n{hist}\n\nCustomer: {user_msg}"
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
            req = urllib.request.Request(url, data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=12) as resp:
                txt = json.loads(resp.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"].strip()
                if txt:
                    push_history(uid, "Assistant", txt)
                    return txt
        except Exception as e:
            notify_admin_error(f"Gemini error: {e}")
    for cat in ("non_root", "root", "root_srv"):
        for _, name, st, pr in DB["stock"][cat]:
            if name.lower() in low or any(w in low for w in name.lower().split()):
                ans = f"স্যার, <b>{name}</b> ({st}) এর তথ্য:\n• প্যাকেজ/দাম: {pr}\n• পেমেন্ট: Nagad <code>{NAGAD}</code> / bKash <code>{BKASH}</code>\n\nস্যার, আপনি কি নিতে চান?"
                push_history(uid, "Assistant", ans)
                return ans
    if any(w in low for w in ["nagad", "bkash", "payment", "পেমেন্ট", "নগদ", "বিকাশ"]):
        ans = f"স্যার, পেমেন্ট নম্বর:\n• Nagad: <code>{NAGAD}</code>\n• bKash: <code>{BKASH}</code>\n\n{stock_txt}"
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
        v = int(p["val"])
        return max(0, price - v), f"{c} (-{v} TK)"
    v = int(p["val"])
    return max(0, round(price * (100 - v) / 100)), f"{c} (-{v}%)"


def home_kb():
    kb = MK(row_width=2)
    kb.add(BTN("📱 ROOT SERVICE", callback_data="root_srv"), BTN("💎 FF PANEL SHOP", callback_data="shop"))
    kb.add(BTN("📊 Live Stock", callback_data="stock"), BTN("💳 Payment Info", callback_data="pay:home"))
    kb.add(BTN("📂 Latest Files", url=URL_ADMIN), BTN("💬 Live Chat", callback_data="ai_chat"))

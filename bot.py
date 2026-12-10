import os, json, urllib.request, telebot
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
PROMOS = {"ALVI10": 10, "SAVE50": 50}

bot = telebot.TeleBot(BOT_TOKEN)
STATES = {}
CHAT_MODES = set()

STORE_KNOWLEDGE = (
    "You are the AI Live Chat Agent for ALVI ROOT SERVICE (Admin: @sheikhtasin1320). "
    "Answer briefly, politely, and helpfully in Bangla/English matching the user. "
    f"Payment numbers: Nagad {NAGAD}, bKash {BKASH}. "
    "Promo codes: ALVI10 (10% off), SAVE50 (50 TK off). "
    "Non-Root Panels: DRIP CLIENT (1d 30TK, 3d 70TK, 7d 140TK, 30d 430TK), DRIP WIRE (6h 30TK, 24h 90TK, 7d 340TK, 30d 850TK). "
    "Root Panels: ANGRY MOD (1d 70TK, 7d 300TK, 30d 800TK), CRACK MASTER (1d 50TK, 7d 190TK, 30d 450TK), DOLPHIN (7d 500TK, 15d 900TK, 31d 1500TK). "
    "Also offers Bootloader Unlock, Root, Magisk/KernelSU & Unbrick support."
)


def ask_ai_agent(user_msg):
    low = (user_msg or "").lower()
    if GEMINI_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
            payload = {
                "contents": [{"parts": [{"text": f"{STORE_KNOWLEDGE}\n\nCustomer: {user_msg}"}]}]
            }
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

    if any(w in low for w in ["nagad", "bkash", "payment", "পেমেন্ট", "নগদ", "বিকাশ"]):
        return f"💳 পেমেন্ট নম্বর:\n• Nagad: <code>{NAGAD}</code>\n• bKash: <code>{BKASH}</code>\nপেমেন্ট করে TrxID দিয়ে অর্ডার করতে পারেন।"
    if any(w in low for w in ["dolphin", "ডলফিন"]):
        return "🐬 <b>DOLPHIN (Root)</b> প্রাইস:\n• 7 Days - 500 TK\n• 15 Days - 900 TK\n• 31 Days - 1500 TK"
    if any(w in low for w in ["price", "দাম", "panel", "প্যানেল", "root", "রুট"]):
        return "💎 আমাদের Non-Root ও Root প্যানেল আছে। দোকান থেকে প্যানেল বেছে সরাসরি Buy বাটনে চাপতে পারেন, অথবা নির্দিষ্ট প্যানেলের নাম লিখুন।"
    if any(w in low for w in ["promo", "discount", "ছাড়", "প্রোমো"]):
        return "🎟️ প্রোমো কোড: <code>ALVI10</code> (10% ছাড়) এবং <code>SAVE50</code> (50 TK ছাড়)।"
    return (
        "🤖 <b>AI Live Agent:</b> আপনার মেসেজটি পেয়েছি! প্যানেলের দাম, পেমেন্ট বা রুট সাপোর্ট সম্পর্কে জানতে প্রশ্ন করুন—"
        f"অথবা সরাসরি অ্যাডমিনের সাথে কথা বলতে @{ADMIN_USER}-এ নক দিন।"
    )


def disc(price, code):
    c = (code or "").strip().upper()
    if c not in PROMOS:
        return price, "None"
    v = PROMOS[c]
    if c == "SAVE50":
        return max(0, price - v), f"{c} (-{v} TK)"
    return max(0, round(price * (100 - v) / 100)), f"{c} (-{v}%)"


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
    kb.add(BTN("📩 Talk to Human Admin", url=URL_ADMIN))
    kb.add(BTN("❌ Exit Live Chat", callback_data="home"))
    return kb


@bot.message_handler(commands=["start"])
def on_start(m):
    STATES.pop(m.from_user.id, None)
    CHAT_MODES.discard(m.from_user.id)
    txt = "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n🛡️ 100% Trusted & Secure\n⚡ Instant Auto Delivery\n🎧 24/7 Support Available\n\nSelect a service:"
    bot.send_message(m.chat.id, txt, parse_mode="HTML", reply_markup=home_kb())


@bot.message_handler(func=lambda m: m.from_user.id in STATES)
def on_order_msg(m):
    uid = m.from_user.id
    s = STATES.get(uid)
    if not s:
        return
    t = (m.text or "").strip()
    if s["step"] == "uid":
        s["uid_val"] = t
        s["step"] = "promo"
        bot.send_message(m.chat.id, "🎟️ Promo code (<code>ALVI10</code> / <code>SAVE50</code>) or <code>SKIP</code>:", parse_mode="HTML")
    elif s["step"] == "promo":
        fp, pl = disc(s["price"], "" if t.upper() == "SKIP" else t)
        s["final"], s["promo"] = fp, pl
        s["step"] = "trx"
        bot.send_message(m.chat.id, f"💰 Total: <b>{fp} TK</b> ({pl})\nNagad: <code>{NAGAD}</code> | bKash: <code>{BKASH}</code>\n\nSend <b>Method + TrxID</b>:", parse_mode="HTML")
    elif s["step"] == "trx":
        STATES.pop(uid, None)
        u = f"@{m.from_user.username}" if m.from_user.username else "No username"
        card = f"🚨 <b>NEW ORDER</b> 🚨\nBuyer: {m.from_user.first_name} ({u})\nID: <code>{uid}</code>\nItem: <b>{s['item']}</b> ({s['pkg']})\nUID/Device: <code>{s['uid_val']}</code>\nPromo: {s['promo']}\nAmount: <b>{s['final']} TK</b>\nTrxID: <code>{t}</code>"
        if ADMIN_ID:
            akb = MK(row_width=2).add(BTN("✅ Approve", callback_data=f"ok:{uid}"), BTN("❌ Reject", callback_data=f"no:{uid}"))
            bot.send_message(ADMIN_ID, card, parse_mode="HTML", reply_markup=akb)
        bot.send_message(m.chat.id, "✅ Order submitted! Admin will verify soon.", reply_markup=back_kb("home"))


@bot.message_handler(func=lambda m: m.from_user.id in CHAT_MODES)
def on_ai_chat_msg(m):
    reply = ask_ai_agent((m.text or "").strip())
    bot.send_message(m.chat.id, reply, parse_mode="HTML", reply_markup=ai_chat_kb())


@bot.callback_query_handler(func=lambda c: True)
def on_cb(c):
    d = c.data or ""
    cid, mid = c.message.chat.id, c.message.message_id
    try:
        if d == "home":
            STATES.pop(c.from_user.id, None)
            CHAT_MODES.discard(c.from_user.id)
            txt = "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n🛡️ 100% Trusted & Secure\n⚡ Instant Auto Delivery\n🎧 24/7 Support Available\n\nSelect a service:"
            bot.edit_message_text(txt, cid, mid, parse_mode="HTML", reply_markup=home_kb())
        elif d == "ai_chat":
            STATES.pop(c.from_user.id, None)
            CHAT_MODES.add(c.from_user.id)
            bot.edit_message_text(
                "🤖 <b>AI LIVE CHAT STARTED</b>\n\nএখন আপনার প্রশ্ন বা সমস্যা লিখে পাঠান—AI এজেন্ট সাথে সাথে উত্তর দেবে।",
                cid,
                mid,
                parse_mode="HTML",
                reply_markup=ai_chat_kb(),
            )
        elif d == "stock":
            stxt = (
                "📊 <b>LIVE STOCK RADAR</b>\n\n"
                "🛡️ Non-Root: DRIP CLIENT (🟢 In Stock), DRIP WIRE (🟡 High Demand)\n"
                "♻️ Root: ANGRY MOD (🟢 In Stock), CRACK MASTER (🟢 In Stock), DOLPHIN (🟢 In Stock)\n"
                "📱 Root Service: 🟢 Active"
            )
            bot.edit_message_text(stxt, cid, mid, parse_mode="HTML", reply_markup=back_kb("home"))
        elif d.startswith("pay:"):
            bk = d.split(":", 1)[1]
            ptxt = f"💳 <b>PAYMENT METHODS</b>\n\nbKash: <code>{BKASH}</code>\nNagad: <code>{NAGAD}</code>\n\nPay & send TrxID or message @{ADMIN_USER}."
            bot.edit_message_text(ptxt, cid, mid, parse_mode="HTML", reply_markup=back_kb(bk))
        elif d == "root_srv":
            kb = MK(row_width=1).add(BTN("🔓 Bootloader & Root (🟢 Active)", callback_data="rsrv:boot"), BTN("« Back", callback_data="home"))
            bot.edit_message_text("📱 <b>ROOT SERVICE</b>", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d == "rsrv:boot":
            kb = MK(row_width=1).add(BTN("⚡ Order", callback_data="ord_s:boot"), BTN("💳 Payment Info", callback_data="pay:root_srv"), BTN("« Back", callback_data="root_srv"))
            bot.edit_message_text("<b>🔓 Bootloader & Root</b>\n\nRoot, Magisk/KernelSU & Unbrick help.", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d == "ord_s:boot":
            STATES[c.from_user.id] = {"step": "uid", "item": "Bootloader & Root", "pkg": "Root", "price": 0}
            bot.send_message(c.from_user.id, "📱 <b>Bootloader & Root</b>\nSend <b>Phone Model & Android</b>:", parse_mode="HTML")
        elif d == "shop":
            kb = MK(row_width=1).add(BTN("🛡️ NON ROOT PANEL", callback_data="cat:non_root"), BTN("♻️ ROOT PANEL", callback_data="cat:root"), BTN("« Back", callback_data="home"))
            bot.edit_message_text("💎 <b>FF PANEL SHOP</b>", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("cat:"):
            ck = d.split(":", 1)[1]
            kb = MK(row_width=2)
            if ck == "non_root":
                kb.add(BTN("💎 DRIP CLIENT 💎", callback_data="itm:non_root:drip"), BTN("💎 DRIP WIRE 💎", callback_data="itm:non_root:wire"))
                title = "🛡️ NON ROOT PANEL LIST"
            else:
                kb.add(BTN("💎 ANGRY MOD 💎", callback_data="itm:root:angry"), BTN("💎 CRACK MASTER 💎", callback_data="itm:root:crack"))
                kb.add(BTN("🐬 DOLPHIN", callback_data="itm:root:dolphin"))
                title = "♻️ ROOT PANEL LIST"
            kb.add(BTN("« Back", callback_data="shop"))
            bot.edit_message_text(f"<b>{title}</b>", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("itm:"):
            _, ck, ik = d.split(":", 2)
            catalog = {
                ("non_root", "drip"): ("💎 DRIP CLIENT 💎", "• 1 Day - 30 TK\n• 3 Days - 70 TK\n• 7 Days - 140 TK\n• 30 Days - 430 TK", {"1 Day": 30, "3 Days": 70, "7 Days": 140, "30 Days": 430}),
                ("non_root", "wire"): ("💎 DRIP WIRE 💎", "• 6 Hours - 30 TK\n• 24 Hours - 90 TK\n• 7 Days - 340 TK\n• 30 Days - 850 TK", {"6 Hours": 30, "24 Hours": 90, "7 Days": 340, "30 Days": 850}),
                ("root", "angry"): ("💎 ANGRY MOD 💎", "• 1 Day - 70 TK\n• 7 Days - 300 TK\n• 30 Days - 800 TK", {"1 Day": 70, "7 Days": 300, "30 Days": 800}),
                ("root", "crack"): ("💎 CRACK MASTER 💎", "• 1 Day - 50 TK\n• 7 Days - 190 TK\n• 30 Days - 450 TK", {"1 Day": 50, "7 Days": 190, "30 Days": 450}),
                ("root", "dolphin"): ("🐬 DOLPHIN", "• 7 Days - 500 TK\n• 15 Days - 900 TK\n• 31 Days - 1500 TK", {"7 Days": 500, "15 Days": 900, "31 Days": 1500}),
            }
            n, ptxt, pks = catalog[(ck, ik)]
            kb = MK(row_width=2)
            kb.add(*[BTN(f"⚡ {pk}", callback_data=f"buy:{ck}:{ik}:{pk}") for pk in pks])
            kb.add(BTN("💳 Payment Info", callback_data=f"pay:itm:{ck}:{ik}"), BTN("« Back", callback_data=f"cat:{ck}"))
            bot.edit_message_text(f"<b>{n}</b>\n\n{ptxt}", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("buy:"):
            _, ck, ik, pk = d.split(":", 3)
            prices = {"1 Day": 30, "3 Days": 70, "7 Days": 140, "30 Days": 430, "6 Hours": 30, "24 Hours": 90, "15 Days": 900, "31 Days": 1500}
            if ik == "wire" and pk == "7 Days": pr = 340
            elif ik == "wire" and pk == "30 Days": pr = 850
            elif ik == "angry": pr = {"1 Day": 70, "7 Days": 300, "30 Days": 800}[pk]
            elif ik == "crack": pr = {"1 Day": 50, "7 Days": 190, "30 Days": 450}[pk]
            elif ik == "dolphin": pr = {"7 Days": 500, "15 Days": 900, "31 Days": 1500}[pk]
            else: pr = prices.get(pk, 0)
            STATES[c.from_user.id] = {"step": "uid", "item": ik.upper(), "pkg": pk, "price": pr}
            bot.send_message(c.from_user.id, f"⚡ <b>{ik.upper()}</b> - {pk} ({pr} TK)\nSend <b>Game UID / Device</b>:", parse_mode="HTML")
        elif d.startswith("ok:") or d.startswith("no:"):
            act, bid = d.split(":", 1)
            bid = int(bid)
            if act == "ok":
                bot.send_message(bid, f"🎉 Order Approved! Contact @{ADMIN_USER}.")
                bot.edit_message_text((c.message.html_text or c.message.text) + "\n\n✅ APPROVED", cid, mid, parse_mode="HTML")
            else:
                bot.send_message(bid, f"❌ Order Rejected. Contact @{ADMIN_USER}.")
                bot.edit_message_text((c.message.html_text or c.message.text) + "\n\n❌ REJECTED", cid, mid, parse_mode="HTML")
        elif d == "prof":
            u = c.from_user
            un = f"@{u.username}" if u.username else "None"
            pt = f"👤 <b>PROFILE</b>\n\nName: <b>{u.first_name}</b>\nUser: {un}\nID: <code>{u.id}</code>\nBalance: ৳0.00"
            bot.edit_message_text(pt, cid, mid, parse_mode="HTML", reply_markup=back_kb("home"))
        bot.answer_callback_query(c.id)
    except Exception:
        bot.answer_callback_query(c.id)


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling(skip_pending=True)

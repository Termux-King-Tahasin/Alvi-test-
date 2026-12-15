import os
import time
import telebot
from telebot.types import InlineKeyboardMarkup as MK, InlineKeyboardButton as BTN

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing!")

ADMIN_USER = "sheikhtasin1320"
ADMIN_ID = int(os.getenv("ADMIN_ID", os.getenv("ADMIN_CHAT_ID", "0")).strip() or "0")

BKASH = "01XXXXXXXXX"
NAGAD = "01950173170"

# রুট সার্ভিসের ডিফল্ট প্রাইজ (পরবর্তীতে সহজেই বদলে নিতে পারবেন)
BOOT_UNLOCK_PRICE = 300
ROOT_FIX_PRICE = 400
UNBRICK_PRICE = 500

URL_ADMIN = "https://t.me/" + ADMIN_USER

ROOT_SERVICES = {
    "boot": {
        "btn": f"🔓 বুটলোডার আনলক ({BOOT_UNLOCK_PRICE} TK)",
        "title": "🔓 <b>বুটলোডার আনলক সার্ভিস</b>",
        "desc": (
            "ফোনের বুটলোডার আনলক ও প্রয়োজনীয় গাইডলাইন সাপোর্ট।\n"
            "• শুরুর চার্জ: <b>{} TK</b>\n"
            "• নোট: আনলকের আগে জরুরি ডেটা ব্যাকআপ রাখবেন।"
        ).format(BOOT_UNLOCK_PRICE),
        "price": BOOT_UNLOCK_PRICE,
        "pkg": "Bootloader Unlock",
        "ask": "📱 <b>বুটলোডার আনলক</b>\nফোনের <b>মডেল, Android/OS ভার্সন</b> এবং <b>PC আছে কি না</b> লিখে পাঠান:",
    },
    "root": {
        "btn": f"⚙️ রুট (Magisk / KernelSU) ({ROOT_FIX_PRICE} TK)",
        "title": "⚙️ <b>রুট সেটআপ সার্ভিস</b>",
        "desc": (
            "Magisk, KernelSU বা সংশ্লিষ্ট রুট সেটআপ ও ফিক্স সাপোর্ট।\n"
            "• শুরুর চার্জ: <b>{} TK</b>\n"
            "• নোট: বর্তমান ফোনের অবস্থা ও ভার্সন ঠিকভাবে জানাবেন।"
        ).format(ROOT_FIX_PRICE),
        "price": ROOT_FIX_PRICE,
        "pkg": "Root Setup",
        "ask": "⚙️ <b>রুট সেটআপ</b>\nফোনের <b>মডেল, Android ভার্সন</b> এবং <b>কাঙ্ক্ষিত রুট মেথড/PC স্ট্যাটাস</b> লিখে পাঠান:",
    },
    "unbrick": {
        "btn": f"🛠️ আনব্রিক ও ফিক্স ({UNBRICK_PRICE} TK)",
        "title": "🛠️ <b>আনব্রিক ও রিকভারি ফিক্স</b>",
        "desc": (
            "Bootloop, Soft-brick বা ফ্ল্যাশিং সমস্যার সমাধান।\n"
            "• শুরুর চার্জ: <b>{} TK</b>\n"
            "• নোট: ফোন এখন কীভাবে আটকে আছে তা সংক্ষেপে লিখবেন।"
        ).format(UNBRICK_PRICE),
        "price": UNBRICK_PRICE,
        "pkg": "Unbrick & Fix",
        "ask": "🛠️ <b>আনব্রিক ও ফিক্স</b>\nফোনের <b>মডেল, বর্তমান সমস্যা (Bootloop/Fastboot/Logo)</b> ও <b>PC আছে কি না</b> পাঠান:",
    },
}

STOCK = {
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
        ["boot", "বুটলোডার আনলক", "🟢 Active", f"{BOOT_UNLOCK_PRICE} TK থেকে শুরু"],
        ["root", "রুট (Magisk / KernelSU)", "🟢 Active", f"{ROOT_FIX_PRICE} TK থেকে শুরু"],
        ["unbrick", "আনব্রিক ও ফিক্স", "🟢 Active", f"{UNBRICK_PRICE} TK থেকে শুরু"],
    ],
}

STATES = {}
CHAT_MODES = set()

bot = telebot.TeleBot(BOT_TOKEN)


def is_admin(uid):
    return bool(ADMIN_ID and uid == ADMIN_ID)


def build_stock_summary():
    lines = ["বর্তমানে আমাদের স্টকে যা যা আছে:\n", "🛡️ <b>Non-Root Panel:</b>"]
    for _, name, st, pr in STOCK["non_root"]:
        lines.append(f"• <b>{name}</b> ({st}) — {pr}")
    lines.append("\n♻️ <b>Root Panel:</b>")
    for _, name, st, pr in STOCK["root"]:
        lines.append(f"• <b>{name}</b> ({st}) — {pr}")
    lines.append("\n📱 <b>Root Service:</b>")
    for _, name, st, pr in STOCK["root_srv"]:
        lines.append(f"• <b>{name}</b> ({st}) — {pr}")
    lines.append("\nস্যার, আপনি কি নিতে চান?")
    return "\n".join(lines)


def quick_reply(msg_text):
    low = (msg_text or "").lower().strip()
    if any(w in low for w in ["nagad", "bkash", "payment", "পেমেন্ট", "নগদ", "বিকাশ"]):
        return (
            f"স্যার, আমাদের পেমেন্ট নম্বর:\n"
            f"• Nagad: <code>{NAGAD}</code>\n"
            f"• bKash: <code>{BKASH}</code>\n\n"
            f"{build_stock_summary()}"
        )
    return f"আসসালামু আলাইকুম স্যার! <b>ALVI ROOT SERVICE</b>-এ স্বাগতম।\n\n{build_stock_summary()}"


def disc(price, code):
    c = (code or "").strip().upper()
    if c == "ALVI10":
        return max(0, round(price * 0.9)), "ALVI10 (-10%)"
    if c == "SAVE50":
        return max(0, price - 50), "SAVE50 (-50 TK)"
    return price, "None"


def home_kb():
    kb = MK(row_width=2)
    kb.add(BTN("📱 ROOT SERVICE", callback_data="root_srv"), BTN("🛒 PANEL SHOP", callback_data="shop"))
    kb.add(BTN("📊 Live Stock", callback_data="stock"), BTN("💳 Payment Info", callback_data="pay:home"))
    kb.add(BTN("📂 Latest Files", url=URL_ADMIN), BTN("💬 Live Chat", callback_data="ai_chat"))
    kb.add(BTN("💬 ROOT FEEDBACK", url=URL_ADMIN), BTN("👤 PROFILE", callback_data="prof"))
    kb.add(BTN("🆘 SUPPORT", url=URL_ADMIN))
    return kb


def back_kb(cb="home"):
    return MK().add(BTN("« Back", callback_data=cb))


def ai_chat_kb():
    return MK(row_width=1).add(
        BTN("🛒 Go to Panel Shop", callback_data="shop"),
        BTN("📩 Talk to Human Admin", url=URL_ADMIN),
        BTN("❌ Exit Live Chat", callback_data="home"),
    )


@bot.message_handler(commands=["start"])
def on_start(m):
    uid = m.from_user.id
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
        for item in STOCK[cat]:
            if item[0].lower() == k:
                item[2] = st
                ok = True
    bot.reply_to(m, f"✅ <b>{k}</b> -> <b>{st}</b>" if ok else "❌ Key not found.", parse_mode="HTML")


@bot.message_handler(content_types=["text"], func=lambda m: not (m.text or "").startswith("/"))
def on_inbox_text(m):
    uid = m.from_user.id
    t = (m.text or "").strip()

    if uid in STATES:
        s = STATES.get(uid)
        if not s:
            return
        if s["step"] == "uid":
            s["uid_val"], s["step"] = t, "promo"
            bot.send_message(m.chat.id, "🎟️ Promo code (<code>ALVI10</code> / <code>SAVE50</code>) or <code>SKIP</code>:", parse_mode="HTML")
        elif s["step"] == "promo":
            fp, pl = disc(s["price"], "" if t.upper() == "SKIP" else t)
            s["final"], s["promo"], s["step"] = fp, pl, "trx"
            bot.send_message(
                m.chat.id,
                f"💰 Total: <b>{fp} TK</b> ({pl})\nNagad: <code>{NAGAD}</code> | bKash: <code>{BKASH}</code>\n\nSend <b>Method + TrxID</b>:",
                parse_mode="HTML",
            )
        elif s["step"] == "trx":
            STATES.pop(uid, None)
            oid = str(int(time.time()))[-6:]
            u = f"@{m.from_user.username}" if m.from_user.username else "No username"
            card = (
                f"🚨 <b>NEW ORDER #{oid}</b> 🚨\n"
                f"Buyer: {m.from_user.first_name} ({u})\n"
                f"ID: <code>{uid}</code>\n"
                f"Item: <b>{s['item']}</b> ({s['pkg']})\n"
                f"Details/UID: <code>{s['uid_val']}</code>\n"
                f"Promo: {s['promo']}\n"
                f"Amount: <b>{s['final']} TK</b>\n"
                f"TrxID: <code>{t}</code>"
            )
            if ADMIN_ID:
                akb = MK(row_width=2).add(
                    BTN("✅ Approve", callback_data=f"ok:{uid}:{oid}"),
                    BTN("❌ Reject", callback_data=f"no:{uid}:{oid}"),
                )
                bot.send_message(ADMIN_ID, card, parse_mode="HTML", reply_markup=akb)
            bot.send_message(
                m.chat.id,
                f"✅ Order <code>#{oid}</code> submitted! Admin will verify soon.",
                parse_mode="HTML",
                reply_markup=back_kb("home"),
            )
        return

    if uid in CHAT_MODES or m.chat.type == "private":
        bot.send_message(m.chat.id, quick_reply(t), parse_mode="HTML", reply_markup=ai_chat_kb())


@bot.callback_query_handler(func=lambda c: True)
def on_cb(c):
    uid = c.from_user.id
    d = c.data or ""
    cid, mid = c.message.chat.id, c.message.message_id
    try:
        if d == "home":
            STATES.pop(uid, None)
            CHAT_MODES.discard(uid)
            txt = (
                "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n"
                "🛡️ 100% Trusted & Secure\n"
                "⚡ Instant Auto Delivery\n"
                "🎧 24/7 Support Available\n\n"
                "Select a service:"
            )
            bot.edit_message_text(txt, cid, mid, parse_mode="HTML", reply_markup=home_kb())
        elif d == "ai_chat":
            STATES.pop(uid, None)
            CHAT_MODES.add(uid)
            bot.edit_message_text(f"🤖 <b>AI LIVE CHAT</b>\n\n{build_stock_summary()}", cid, mid, parse_mode="HTML", reply_markup=ai_chat_kb())
        elif d == "stock":
            bot.edit_message_text(f"📊 <b>LIVE STOCK RADAR</b>\n\n{build_stock_summary()}", cid, mid, parse_mode="HTML", reply_markup=back_kb("home"))
        elif d.startswith("pay:"):
            bk = d.split(":", 1)[1]
            bot.edit_message_text(
                f"💳 <b>PAYMENT METHODS</b>\n\nbKash: <code>{BKASH}</code>\nNagad: <code>{NAGAD}</code>\n\nPay & send TrxID or message @{ADMIN_USER}.",
                cid,
                mid,
                parse_mode="HTML",
                reply_markup=back_kb(bk),
            )
        elif d == "root_srv":
            kb = MK(row_width=1)
            for sk, info in ROOT_SERVICES.items():
                kb.add(BTN(info["btn"], callback_data=f"rsrv:{sk}"))
            kb.add(BTN("« Back", callback_data="home"))
            bot.edit_message_text(
                "📱 <b>ROOT SERVICE — আলাদা ক্যাটাগরি বেছে নিন</b>",
                cid,
                mid,
                parse_mode="HTML",
                reply_markup=kb,
            )
        elif d.startswith("rsrv:"):
            sk = d.split(":", 1)[1]
            info = ROOT_SERVICES.get(sk)
            if info:
                bot.edit_message_text(
                    f"{info['title']}\n\n{info['desc']}",
                    cid,
                    mid,
                    parse_mode="HTML",
                    reply_markup=MK(row_width=1).add(
                        BTN("⚡ Order Now", callback_data=f"ord_s:{sk}"),
                        BTN("💳 Payment Info", callback_data="pay:root_srv"),
                        BTN("« Back", callback_data="root_srv"),
                    ),
                )
        elif d.startswith("ord_s:"):
            sk = d.split(":", 1)[1]
            info = ROOT_SERVICES.get(sk)
            if info:
                STATES[uid] = {"step": "uid", "item": info["pkg"], "pkg": "Root Service", "price": info["price"]}
                bot.send_message(uid, info["ask"], parse_mode="HTML")
        elif d == "shop":
            CHAT_MODES.discard(uid)
            bot.edit_message_text(
                "🛒 <b>PANEL SHOP</b>",
                cid,
                mid,
                parse_mode="HTML",
                reply_markup=MK(row_width=1).add(
                    BTN("🛡️ NON ROOT PANEL", callback_data="cat:non_root"),
                    BTN("♻️ ROOT PANEL", callback_data="cat:root"),
                    BTN("« Back", callback_data="home"),
                ),
            )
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
            cat = {
                ("non_root", "drip"): ("💎 DRIP CLIENT 💎", "• 1 Day - 30 TK\n• 3 Days - 70 TK\n• 7 Days - 140 TK\n• 30 Days - 430 TK", {"1 Day": 30, "3 Days": 70, "7 Days": 140, "30 Days": 430}),
                ("non_root", "wire"): ("💎 DRIP WIRE 💎", "• 6 Hours - 30 TK\n• 24 Hours - 90 TK\n• 7 Days - 340 TK\n• 30 Days - 850 TK", {"6 Hours": 30, "24 Hours": 90, "7 Days": 340, "30 Days": 850}),
                ("root", "angry"): ("💎 ANGRY MOD 💎", "• 1 Day - 70 TK\n• 7 Days - 300 TK\n• 30 Days - 800 TK", {"1 Day": 70, "7 Days": 300, "30 Days": 800}),
                ("root", "crack"): ("💎 CRACK MASTER 💎", "• 1 Day - 50 TK\n• 7 Days - 190 TK\n• 30 Days - 450 TK", {"1 Day": 50, "7 Days": 190, "30 Days": 450}),
                ("root", "dolphin"): ("🐬 DOLPHIN", "• 7 Days - 500 TK\n• 15 Days - 900 TK\n• 31 Days - 1500 TK", {"7 Days": 500, "15 Days": 900, "31 Days": 1500}),
            }
            n, ptxt, pks = cat[(ck, ik)]
            kb = MK(row_width=2).add(*[BTN(f"⚡ {pk}", callback_data=f"buy:{ck}:{ik}:{pk}") for pk in pks])
            kb.add(BTN("💳 Payment Info", callback_data=f"pay:itm:{ck}:{ik}"), BTN("« Back", callback_data=f"cat:{ck}"))
            bot.edit_message_text(f"<b>{n}</b>\n\n{ptxt}", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("buy:"):
            _, ck, ik, pk = d.split(":", 3)
            pmap = {
                "drip": {"1 Day": 30, "3 Days": 70, "7 Days": 140, "30 Days": 430},
                "wire": {"6 Hours": 30, "24 Hours": 90, "7 Days": 340, "30 Days": 850},
                "angry": {"1 Day": 70, "7 Days": 300, "30 Days": 800},
                "crack": {"1 Day": 50, "7 Days": 190, "30 Days": 450},
                "dolphin": {"7 Days": 500, "15 Days": 900, "31 Days": 1500},
            }
            pr = pmap.get(ik, {}).get(pk, 0)
            STATES[uid] = {"step": "uid", "item": ik.upper(), "pkg": pk, "price": pr}
            bot.send_message(uid, f"⚡ <b>{ik.upper()}</b> - {pk} ({pr} TK)\nSend <b>Game UID / Device</b>:", parse_mode="HTML")
        elif d.startswith("ok:") or d.startswith("no:"):
            if not is_admin(uid):
                bot.answer_callback_query(c.id, "Admin only.")
                return
            act, bid, oid = d.split(":", 2)
            bid = int(bid)
            if act == "ok":
                bot.send_message(bid, f"🎉 স্যার, আপনার অর্ডার <code>#{oid}</code> Approve হয়েছে! বিস্তারিত বা কী-এর জন্য @{ADMIN_USER}-এ যোগাযোগ করুন।", parse_mode="HTML")
                bot.edit_message_text((c.message.html_text or c.message.text) + "\n\n✅ APPROVED", cid, mid, parse_mode="HTML")
            else:
                bot.send_message(bid, f"❌ স্যার, আপনার অর্ডার <code>#{oid}</code> Rejected হয়েছে। সাহায্যের জন্য @{ADMIN_USER}-কে মেসেজ দিন।", parse_mode="HTML")
                bot.edit_message_text((c.message.html_text or c.message.text) + "\n\n❌ REJECTED", cid, mid, parse_mode="HTML")
        elif d == "prof":
            u = c.from_user
            un = f"@{u.username}" if u.username else "None"
            bot.edit_message_text(f"👤 <b>PROFILE</b>\n\nName: <b>{u.first_name}</b>\nUser: {un}\nID: <code>{u.id}</code>", cid, mid, parse_mode="HTML", reply_markup=back_kb("home"))
        bot.answer_callback_query(c.id)
    except Exception:
        bot.answer_callback_query(c.id)


if __name__ == "__main__":
    print("Bot is running...", flush=True)
    try:
        bot.delete_webhook(drop_pending_updates=True)
    except Exception:
        pass
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=25)
        except Exception as e:
            time.sleep(5 if "409" in str(e) else 3)

import os, telebot
from telebot.types import InlineKeyboardMarkup as MK, InlineKeyboardButton as BTN

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing!")

ADMIN_USER = "sheikhtasin1320"
ADMIN_ID = int(os.getenv("ADMIN_ID", os.getenv("ADMIN_CHAT_ID", "0")).strip() or "0")
BKASH = "01XXXXXXXXX"
NAGAD = "01950173170"
URL_ADMIN = "https://t.me/" + ADMIN_USER
PROMOS = {"ALVI10": 10, "SAVE50": 50}

bot = telebot.TeleBot(BOT_TOKEN)
STATES = {}

ROOT_SRV = {
    "boot": ("🔓 Bootloader & Root", "🟢 Active", "Root, Magisk/KernelSU & Unbrick help."),
}

PANELS = {
    "non_root": {
        "title": "🛡️ NON ROOT PANEL LIST",
        "items": {
            "drip_client": ("💎 DRIP CLIENT 💎", "🟢 In Stock", {"1 Day": 30, "3 Days": 70, "7 Days": 140, "30 Days": 430}),
            "drip_wire": ("💎 DRIP WIRE 💎", "🟡 High Demand", {"6 Hours": 30, "24 Hours": 90, "7 Days": 340, "30 Days": 850}),
        },
    },
    "root": {
        "title": "♻️ ROOT PANEL LIST",
        "items": {
            "angry_mod": ("💎 ANGRY MOD 💎", "🟢 In Stock", {"1 Day": 70, "7 Days": 300, "30 Days": 800}),
            "crack_master": ("💎 CRACK MASTER 💎", "🟢 In Stock", {"1 Day": 50, "7 Days": 190, "30 Days": 450}),
            "dolphin": ("🐬 DOLPHIN", "🟢 In Stock", {"7 Days": 500, "15 Days": 900, "31 Days": 1500}),
        },
    },
}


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
    kb.add(BTN("📂 Latest Files", url=URL_ADMIN), BTN("💬 Live Chat", url=URL_ADMIN))
    kb.add(BTN("💬 ROOT FEEDBACK", url=URL_ADMIN), BTN("👤 PROFILE", callback_data="prof"))
    kb.add(BTN("🆘 SUPPORT", url=URL_ADMIN))
    return kb


def back_kb(cb="home"):
    return MK().add(BTN("« Back", callback_data=cb))


@bot.message_handler(commands=["start"])
def on_start(m):
    STATES.pop(m.from_user.id, None)
    txt = "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n🛡️ 100% Trusted & Secure\n⚡ Instant Auto Delivery\n🎧 24/7 Support Available\n\nSelect a service:"
    bot.send_message(m.chat.id, txt, parse_mode="HTML", reply_markup=home_kb())


@bot.message_handler(commands=["setstock"])
def on_setstock(m):
    if ADMIN_ID and m.from_user.id != ADMIN_ID:
        return
    p = (m.text or "").split(maxsplit=2)
    if len(p) < 3:
        bot.reply_to(m, "Use: <code>/setstock dolphin Out of Stock</code>", parse_mode="HTML")
        return
    k, st = p[1].lower(), p[2]
    ok = False
    for c in PANELS.values():
        if k in c["items"]:
            n, _, pk = c["items"][k]
            c["items"][k] = (n, st, pk)
            ok = True
    if k in ROOT_SRV:
        n, _, d = ROOT_SRV[k]
        ROOT_SRV[k] = (n, st, d)
        ok = True
    bot.reply_to(m, f"✅ <b>{k}</b> -> <b>{st}</b>" if ok else "❌ Not found.", parse_mode="HTML")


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


@bot.callback_query_handler(func=lambda c: True)
def on_cb(c):
    d = c.data or ""
    cid, mid = c.message.chat.id, c.message.message_id
    try:
        if d == "home":
            STATES.pop(c.from_user.id, None)
            txt = "✨ <b>WELCOME TO ALVI ROOT SERVICE</b> ✨\n\n🛡️ 100% Trusted & Secure\n⚡ Instant Auto Delivery\n🎧 24/7 Support Available\n\nSelect a service:"
            bot.edit_message_text(txt, cid, mid, parse_mode="HTML", reply_markup=home_kb())
        elif d == "stock":
            lines = ["📊 <b>LIVE STOCK RADAR</b>\n"]
            for cat in PANELS.values():
                lines.append(f"<b>{cat['title']}</b>")
                for _, st, _ in cat["items"].values():
                    lines.append(f"  {cat['title'].split()[1]} item — <b>{st}</b>")
            for n, st, _ in ROOT_SRV.values():
                lines.append(f"  {n} — <b>{st}</b>")
            bot.edit_message_text("\n".join(lines), cid, mid, parse_mode="HTML", reply_markup=back_kb("home"))
        elif d.startswith("pay:"):
            bk = d.split(":", 1)[1]
            ptxt = f"💳 <b>PAYMENT METHODS</b>\n\nbKash: <code>{BKASH}</code>\nNagad: <code>{NAGAD}</code>\n\nPay & send TrxID or message @{ADMIN_USER}."
            bot.edit_message_text(ptxt, cid, mid, parse_mode="HTML", reply_markup=back_kb(bk))
        elif d == "root_srv":
            kb = MK(row_width=1)
            for k, (n, st, _) in ROOT_SRV.items():
                kb.add(BTN(f"{n} ({st})", callback_data=f"rsrv:{k}"))
            kb.add(BTN("« Back", callback_data="home"))
            bot.edit_message_text("📱 <b>ROOT SERVICE</b>", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("rsrv:"):
            k = d.split(":", 1)[1]
            n, st, desc = ROOT_SRV[k]
            kb = MK(row_width=1).add(BTN("⚡ Order", callback_data=f"ord_s:{k}"), BTN("💳 Payment Info", callback_data="pay:root_srv"), BTN("« Back", callback_data="root_srv"))
            bot.edit_message_text(f"<b>{n}</b> ({st})\n\n{desc}", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("ord_s:"):
            k = d.split(":", 1)[1]
            n, _, _ = ROOT_SRV[k]
            STATES[c.from_user.id] = {"step": "uid", "item": n, "pkg": "Root", "price": 0}
            bot.send_message(c.from_user.id, f"📱 <b>{n}</b>\nSend <b>Phone Model & Android</b>:", parse_mode="HTML")
        elif d == "shop":
            kb = MK(row_width=1).add(BTN("🛡️ NON ROOT PANEL", callback_data="cat:non_root"), BTN("♻️ ROOT PANEL", callback_data="cat:root"), BTN("« Back", callback_data="home"))
            bot.edit_message_text("💎 <b>FF PANEL SHOP</b>", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("cat:"):
            ck = d.split(":", 1)[1]
            cat = PANELS[ck]
            kb = MK(row_width=2)
            kb.add(*[BTN(v[0], callback_data=f"itm:{ck}:{ik}") for ik, v in cat["items"].items()])
            kb.add(BTN("« Back", callback_data="shop"))
            bot.edit_message_text(f"<b>{cat['title']}</b>", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("itm:"):
            _, ck, ik = d.split(":", 2)
            n, st, pks = PANELS[ck]["items"][ik]
            ptxt = "\n".join([f"• {pk} - {pr} TK" for pk, pr in pks.items()])
            kb = MK(row_width=2)
            kb.add(*[BTN(f"⚡ {pk}", callback_data=f"buy:{ck}:{ik}:{pk}") for pk in pks])
            kb.add(BTN("💳 Payment Info", callback_data=f"pay:itm:{ck}:{ik}"), BTN("« Back", callback_data=f"cat:{ck}"))
            bot.edit_message_text(f"<b>{n}</b> ({st})\n\n{ptxt}", cid, mid, parse_mode="HTML", reply_markup=kb)
        elif d.startswith("buy:"):
            _, ck, ik, pk = d.split(":", 3)
            n, _, pks = PANELS[ck]["items"][ik]
            pr = pks[pk]
            STATES[c.from_user.id] = {"step": "uid", "item": n, "pkg": pk, "price": pr}
            bot.send_message(c.from_user.id, f"⚡ <b>{n}</b> - {pk} ({pr} TK)\nSend <b>Game UID / Device</b>:", parse_mode="HTML")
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

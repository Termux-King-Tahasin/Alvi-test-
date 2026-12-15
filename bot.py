import html
import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# ================== ডাটাবেজ (রুট সার্ভিস) ==================
INFINIX_MEDIATEK = {
    "GT Series": ["Infinix GT 10 Pro", "Infinix GT 20 Pro", "Infinix GT 30", "Infinix GT 30 Pro", "Infinix GT 50 Pro"],
    "Zero Series": ["Infinix Zero", "Infinix Zero 2", "Infinix Zero 3", "Infinix Zero 4", "Infinix Zero 4 Plus", "Infinix Zero 5", "Infinix Zero 5 Pro", "Infinix Zero 8", "Infinix Zero 8i", "Infinix Zero 5G", "Infinix Zero 5G 2023", "Infinix Zero 20", "Infinix Zero 30 4G", "Infinix Zero 30 5G", "Infinix Zero 40 4G", "Infinix Zero 40 5G", "Infinix Zero Flip", "Infinix Zero Ultra", "Infinix Zero X", "Infinix Zero X Neo", "Infinix Zero X Pro"],
    "Note Series": ["Infinix Note 12", "Infinix Note 30", "Infinix Note 40", "Infinix Note 50", "Infinix Note 60"],
    "Hot Series": ["Infinix Hot 10", "Infinix Hot 20", "Infinix Hot 30", "Infinix Hot 40", "Infinix Hot 50", "Infinix Hot 60"],
    "Smart Series": ["Infinix Smart 5", "Infinix Smart 6", "Infinix Smart 7", "Infinix Smart 8", "Infinix Smart 9"],
}
INFINIX_UNISOC = {
    "Smart Series": ["Infinix Smart 6", "Infinix Smart 7", "Infinix Smart 8", "Infinix Smart 9 HD", "Infinix Smart 10"],
    "Hot Series": ["Infinix Hot 12 Play", "Infinix Hot 20 Play", "Infinix Hot 30i", "Infinix Hot 40i"],
}
TECNO_MEDIATEK = {
    "Phantom Series": ["Tecno Phantom X", "Tecno Phantom X2", "Tecno Phantom V Fold"],
    "Camon Series": ["Tecno Camon 18", "Tecno Camon 19", "Tecno Camon 20", "Tecno Camon 30", "Tecno Camon 40"],
    "Pova Series": ["Tecno Pova 2", "Tecno Pova 3", "Tecno Pova 4", "Tecno Pova 5", "Tecno Pova 6"],
    "Spark Series": ["Tecno Spark 8", "Tecno Spark 9", "Tecno Spark 10", "Tecno Spark 20", "Tecno Spark 30"],
}
TECNO_UNISOC = {
    "Spark Series": ["Tecno Spark 8C", "Tecno Spark 9T", "Tecno Spark 10C", "Tecno Spark 40C"],
    "Pop Series": ["Tecno Pop 5", "Tecno Pop 6", "Tecno Pop 7", "Tecno Pop 8"],
}
XIAOMI_GLOBAL = {
    "Xiaomi": ["Xiaomi 13", "Xiaomi 14", "Xiaomi 15", "Xiaomi 17"],
    "Redmi": ["Redmi Note 12", "Redmi Note 13", "Redmi Note 14", "Redmi 12", "Redmi 13"],
    "POCO": ["POCO F5", "POCO F6", "POCO X6 Pro", "POCO X7", "POCO M6"],
}
XIAOMI_CHINA = {
    "Xiaomi": ["Xiaomi 14 Pro", "Xiaomi 14 Ultra", "Xiaomi 15 Pro"],
    "Redmi K Series": ["Redmi K60", "Redmi K70", "Redmi K80"],
    "Redmi Note": ["Redmi Note 12 Turbo", "Redmi Note 13 Pro"],
}
XIAOMI_MIUI = {
    "Popular MIUI Models": ["Xiaomi 13", "Xiaomi 12", "Redmi Note 11", "POCO F4"],
}
MOTOROLA_PHONES = {
    "Qualcomm (Snapdragon)": ["Motorola Edge 30 Ultra", "Motorola Edge 40 Pro", "Motorola Moto G84"],
    "MediaTek": ["Motorola Edge 40", "Motorola Moto G73"],
}
SAMSUNG_PHONES = {
    "One UI 7 & Below": ["Samsung Galaxy S21", "Samsung Galaxy A73", "Samsung Galaxy A53", "Samsung Galaxy M34"],
    "Below One UI 7": ["Samsung Galaxy S20 FE", "Samsung Galaxy A52", "Samsung Galaxy M31"],
}

ROOT_CATALOG = {
    "inf_mtk_pc": ("Infinix Unlock + Root", "1000 TK (PC)", "inf_mtk", INFINIX_MEDIATEK),
    "inf_mtk_nopc": ("Infinix Unlock + Root", "1100 TK (Without PC)", "inf_mtk", INFINIX_MEDIATEK),
    "inf_uni_pc": ("Infinix Unlock + Root", "1000 TK (Unisoc PC)", "inf_unisoc", INFINIX_UNISOC),
    "tec_mtk_pc": ("Tecno Unlock + Root", "1000 TK (PC)", "tec_mtk", TECNO_MEDIATEK),
    "tec_mtk_nopc": ("Tecno Unlock + Root", "1100 TK (Without PC)", "tec_mtk", TECNO_MEDIATEK),
    "tec_uni_pc": ("Tecno Unlock + Root", "1400 TK (Unisoc)", "tec_unisoc", TECNO_UNISOC),
    "xi_pc_global": ("Xiaomi Unlock + Root", "1200 TK (Global MIUI)", "xi_pc", XIAOMI_GLOBAL),
    "xi_nopc_global": ("Xiaomi Unlock + Root", "2000 TK (Global HyperOS)", "brand_xiaomi", XIAOMI_GLOBAL),
    "xi_pc_china": ("Xiaomi Unlock + Root", "2600 TK (Chinese)", "xi_pc", XIAOMI_CHINA),
    "xi_pc_miui": ("Xiaomi Unlock + Root", "1200 TK (MIUI)", "xi_pc", XIAOMI_MIUI),
    "moto_lock": ("Motorola Unlock + Root", "1500 TK (Country Lock)", "brand_motorola", MOTOROLA_PHONES),
    "moto_nolock": ("Motorola Unlock + Root", "1000 TK (No Lock)", "brand_motorola", MOTOROLA_PHONES),
    "sam_pc": ("Samsung Unlock + Root", "1200 TK (With PC)", "brand_samsung", SAMSUNG_PHONES),
    "sam_nopc": ("Samsung Unlock + Root", "1500 TK (Without PC)", "brand_samsung", SAMSUNG_PHONES),
}


def _flatten_models(series_map: dict) -> list[str]:
    models = []
    for _, items in series_map.items():
        models.extend(items)
    return models


def _build_model_keyboard(cat_key: str, series_map: dict, back_data: str) -> InlineKeyboardMarkup:
    keyboard = []
    idx = 0
    for _, models in series_map.items():
        for model in models:
            keyboard.append([InlineKeyboardButton(model, callback_data=f"rm|{cat_key}|{idx}")])
            idx += 1
    keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data=back_data)])
    return InlineKeyboardMarkup(keyboard)


# ================== মেইন বট লজিক ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "✨ <b>WELCOME TO BADHON SERVICE</b> ✨\n\n"
        "🛡️ 100% Trusted & Secure\n"
        "⚡ Instant Auto Delivery\n"
        "🎧 24/7 Support Available\n\n"
        "Please select a service from below:"
    )
    keyboard = [
        [InlineKeyboardButton("📱 ROOT ANY PHONE", callback_data="root_any"), InlineKeyboardButton("💎 FF PANEL SHOP", callback_data="ff_shop")],
        [InlineKeyboardButton("💬 ROOT FEEDBACK", url="https://t.me/badhonfreepanel")],
        [InlineKeyboardButton("👤 PROFILE", callback_data="profile"), InlineKeyboardButton("🆘 SUPPORT", callback_data="support")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="HTML")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup, parse_mode="HTML")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await query.answer()
    data = query.data or ""

    # ================== FF PANEL SHOP লজিক ==================
    if data == "ff_shop":
        text = "✨ <b>SELECT YOUR PANEL TYPE</b> ✨\n\n💎 Premium Keys & Services\n⚡ Instant Auto Delivery\n🔒 100% Secure Payment\n\n👇 Choose a category below:"
        keyboard = [
            [InlineKeyboardButton("📁 NON ROOT PANEL ⚜️", callback_data="ff_cat_nonroot")],
            [InlineKeyboardButton("📁 ROOT PANEL ♻️", callback_data="ff_cat_root")],
            [InlineKeyboardButton("📁 Pc Panel 💻", callback_data="ff_cat_pc")],
            [InlineKeyboardButton("« Back to Menu", callback_data="main_menu")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "ff_cat_root":
        text = "♻️ <b>ROOT PANEL LIST</b> ♻️\n\nনিচের যেকোনো প্যানেলে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("🐬 Dolphin Pluse", callback_data="ff_p_dolphin"), InlineKeyboardButton("😡 Angry Mod", callback_data="ff_p_angry")],
            [InlineKeyboardButton("💥 BR Mods", callback_data="ff_p_brmods"), InlineKeyboardButton("🔨 Crack Master", callback_data="ff_p_crack")],
            [InlineKeyboardButton("⚡ Rapid Core", callback_data="ff_p_rapid"), InlineKeyboardButton("⚔️ Hex Blade", callback_data="ff_p_hex")],
            [InlineKeyboardButton("👻 Unseen Mods", callback_data="ff_p_unseen"), InlineKeyboardButton("🤖 Zytron Pro", callback_data="ff_p_zytron")],
            [InlineKeyboardButton("« Back to Shop", callback_data="ff_shop")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "ff_cat_nonroot":
        text = "⚜️ <b>NON ROOT PANEL LIST</b> ⚜️\n\nনিচের যেকোনো প্যানেলে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("💧 Drip Client", callback_data="ff_p_dripclient"), InlineKeyboardButton("🕸️ Drip Wire", callback_data="ff_p_dripwire")],
            [InlineKeyboardButton("👻 PhanTom", callback_data="ff_p_phantom"), InlineKeyboardButton("⚡ Rezzy Mod", callback_data="ff_p_rezzy")],
            [InlineKeyboardButton("🎮 HG Cheats", callback_data="ff_p_hgcheats"), InlineKeyboardButton("👑 Prime Mod", callback_data="ff_p_primemod")],
            [InlineKeyboardButton("« Back to Shop", callback_data="ff_shop")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "ff_cat_pc":
        text = "💻 <b>PC PANEL LIST</b> 💻\n\nনিচের যেকোনো প্যানেলে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("💥 BR Mods", callback_data="ff_p_pcbrmods"), InlineKeyboardButton("🎯 Dustu Aimkill", callback_data="ff_p_dustu")],
            [InlineKeyboardButton("🔥 Badhon Mods", callback_data="ff_p_badhon")],
            [InlineKeyboardButton("« Back to Shop", callback_data="ff_shop")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data.startswith("ff_p_"):
        panel_catalog = {
            "ff_p_dolphin": ("DOLPHIN PLUSE", "7 Days - 500 Tk\n15 Days - 900 Tk\n31 Days - 1500 Tk", "ff_cat_root"),
            "ff_p_angry": ("ANGRY MOD", "1 Day - 70 Tk\n7 Days - 300 Tk\n15 Days - 500 Tk\n30 Days - 800 Tk", "ff_cat_root"),
            "ff_p_brmods": ("BR MODS", "1 Day - 50 Tk\n10 Days - 380 Tk\n30 Days - 760 Tk", "ff_cat_root"),
            "ff_p_crack": ("CRACK MASTER", "1 Day - 50 Tk\n3 Days - 100 Tk\n7 Days - 190 Tk\n15 Days - 320 Tk\n30 Days - 450 Tk", "ff_cat_root"),
            "ff_p_rapid": ("RAPID CORE", "1 Day - 40 Tk\n7 Days - 190 Tk\n14 Days - 280 Tk\n30 Days - 460 Tk", "ff_cat_root"),
            "ff_p_hex": ("HEX BLADE", "1 Day - 100 Tk\n7 Days - 240 Tk\n10 Days - 290 Tk\n15 Days - 430 Tk\n30 Days - 580 Tk", "ff_cat_root"),
            "ff_p_unseen": ("UNSEEN MODS", "1 Day - 65 Tk\n3 Days - 150 Tk\n7 Days - 380 Tk\n21 Days - 1000 Tk", "ff_cat_root"),
            "ff_p_zytron": ("ZYTRON PRO", "1 Day - 70 Tk\n7 Days - 300 Tk\n15 Days - 501 Tk\n31 Days - 800 Tk", "ff_cat_root"),
            "ff_p_dripclient": ("DRIP CLIENT", "1 Day - 30 Tk\n3 Days - 70 Tk\n7 Days - 140 Tk\n15 Days - 400 Tk\n30 Days - 430 Tk", "ff_cat_nonroot"),
            "ff_p_dripwire": ("DRIP WIRE", "6 Hours - 30 Tk\n12 Hours - 52 Tk\n24 Hours - 90 Tk\n7 Days - 340 Tk\n30 Days - 850 Tk", "ff_cat_nonroot"),
            "ff_p_phantom": ("PHANTOM", "3 Hours - 45 Tk\n6 Hours - 71 Tk\n12 Hours - 95 Tk\n1 Day - 111 Tk", "ff_cat_nonroot"),
            "ff_p_rezzy": ("REZZY MOD", "1 Hour - 10 Tk\n2 Hours - 25 Tk\n6 Hours - 45 Tk\n12 Hours - 120 Tk\n1 Day - 155 Tk\n3 Days - 430 Tk\n7 Days - 590 Tk", "ff_cat_nonroot"),
            "ff_p_hgcheats": ("HG CHEATS", "1 Day - 68 Tk\n7 Days - 170 Tk\n10 Days - 255 Tk\n30 Days - 383 Tk", "ff_cat_nonroot"),
            "ff_p_primemod": ("PRIME MOD", "1 Day - 43 Tk\n3 Days - 130 Tk\n7 Days - 255 Tk\n10 Days - (Coming Soon)", "ff_cat_nonroot"),
            "ff_p_pcbrmods": ("PC BR MODS", "7 Days - 500 Tk\n30 Days - 1200 Tk", "ff_cat_pc"),
            "ff_p_dustu": ("DUSTU AIMKILL", "7 Days - 500 Tk\n30 Days - 1200 Tk", "ff_cat_pc"),
            "ff_p_badhon": ("BADHON MODS", "7 Days - 400 Tk\n30 Days - 1000 Tk", "ff_cat_pc"),
        }
        panel_name, price_list, back_cat = panel_catalog.get(
            data, ("PANEL", "Contact admin for price", "ff_shop")
        )
        text = (
            f"💎 <b>{html.escape(panel_name)}</b> 💎\n\n"
            f"<b>Price List:</b>\n<pre>{html.escape(price_list)}</pre>\n"
            "কিনতে চাইলে নিচের বাটনে ক্লিক করুন:"
        )
        keyboard = [
            [InlineKeyboardButton("🛒 Contact Admin to Buy", url="https://t.me/babyBadhon")],
            [InlineKeyboardButton("« Back", callback_data=back_cat)],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    # ================== ROOT SERVICE লজিক ==================
    elif data == "root_any":
        text = "<b>Select your phone brand:</b>"
        keyboard = [
            [InlineKeyboardButton("Infinix", callback_data="brand_infinix"), InlineKeyboardButton("Tecno", callback_data="brand_tecno")],
            [InlineKeyboardButton("Xiaomi", callback_data="brand_xiaomi"), InlineKeyboardButton("Motorola", callback_data="brand_motorola")],
            [InlineKeyboardButton("Samsung", callback_data="brand_samsung")],
            [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "main_menu":
        await start(update, context)

    elif data == "brand_infinix":
        text = "<b>Select Infinix Processor:</b>"
        keyboard = [
            [InlineKeyboardButton("MediaTek", callback_data="inf_mtk")],
            [InlineKeyboardButton("Unisoc", callback_data="inf_unisoc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="root_any")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "inf_mtk":
        text = "<b>Infinix MediaTek Section:</b>"
        keyboard = [
            [InlineKeyboardButton("PC", callback_data="inf_mtk_pc"), InlineKeyboardButton("Without PC", callback_data="inf_mtk_nopc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="brand_infinix")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "inf_unisoc":
        text = "<b>Infinix Unisoc Section (Only PC):</b>"
        keyboard = [
            [InlineKeyboardButton("PC", callback_data="inf_uni_pc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="brand_infinix")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "brand_tecno":
        text = "<b>Select Tecno Processor:</b>"
        keyboard = [
            [InlineKeyboardButton("MediaTek", callback_data="tec_mtk")],
            [InlineKeyboardButton("Unisoc", callback_data="tec_unisoc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="root_any")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "tec_mtk":
        text = "<b>Tecno MediaTek Section:</b>"
        keyboard = [
            [InlineKeyboardButton("PC", callback_data="tec_mtk_pc"), InlineKeyboardButton("Without PC", callback_data="tec_mtk_nopc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="brand_tecno")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "tec_unisoc":
        text = "<b>Tecno Unisoc Section:</b>"
        keyboard = [
            [InlineKeyboardButton("Unisoc (1400 TK)", callback_data="tec_uni_pc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="brand_tecno")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "brand_xiaomi":
        text = "<b>Xiaomi Section:</b>"
        keyboard = [
            [InlineKeyboardButton("PC", callback_data="xi_pc"), InlineKeyboardButton("Without PC", callback_data="xi_nopc_global")],
            [InlineKeyboardButton("⬅️ Back", callback_data="root_any")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "xi_pc":
        text = "<b>Select Region for PC:</b>"
        keyboard = [
            [InlineKeyboardButton("Global", callback_data="xi_pc_global"), InlineKeyboardButton("Chinese", callback_data="xi_pc_china")],
            [InlineKeyboardButton("MIUI", callback_data="xi_pc_miui")],
            [InlineKeyboardButton("⬅️ Back", callback_data="brand_xiaomi")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "brand_motorola":
        text = "<b>Select Motorola Option:</b>"
        keyboard = [
            [InlineKeyboardButton("Country Lock (1500 TK)", callback_data="moto_lock")],
            [InlineKeyboardButton("No Lock (1000 TK)", callback_data="moto_nolock")],
            [InlineKeyboardButton("⬅️ Back", callback_data="root_any")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "brand_samsung":
        text = "<b>Samsung Section:</b>"
        keyboard = [
            [InlineKeyboardButton("PC", callback_data="sam_pc"), InlineKeyboardButton("Without PC", callback_data="sam_nopc")],
            [InlineKeyboardButton("⬅️ Back", callback_data="root_any")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data in ROOT_CATALOG:
        _, _, back_data, series_map = ROOT_CATALOG[data]
        await query.edit_message_text(
            "<b>Select your model:</b>",
            reply_markup=_build_model_keyboard(data, series_map, back_data),
            parse_mode="HTML",
        )

    elif data.startswith("rm|"):
        try:
            _, cat_key, idx_str = data.split("|", 2)
            idx = int(idx_str)
            service_label, price_label, _, series_map = ROOT_CATALOG[cat_key]
            models = _flatten_models(series_map)
            model_name = models[idx]
        except Exception:
            await query.edit_message_text(
                "<b>Invalid selection. Please try again.</b>",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]),
                parse_mode="HTML",
            )
            return

        text = (
            f"<b>Phone:</b> {html.escape(model_name)}\n"
            f"<b>Service:</b> {html.escape(service_label)}\n"
            f"<b>Price:</b> {html.escape(price_label)}\n\n"
            "<b>Contact us by clicking the button below.</b>"
        )
        keyboard = [
            [InlineKeyboardButton("💬 Contact Admin (Nock)", url="https://t.me/babyBadhon")],
            [InlineKeyboardButton("⬅️ Back", callback_data="root_any")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    elif data == "profile":
        user = query.from_user
        uname = f"@{html.escape(user.username)}" if user.username else "N/A"
        text = (
            "<b>👤 YOUR PROFILE</b>\n\n"
            f"<b>Name:</b> {html.escape(user.full_name)}\n"
            f"<b>Username:</b> {uname}\n"
            f"<b>User ID:</b> <code>{user.id}</code>"
        )
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]),
            parse_mode="HTML",
        )

    elif data == "support":
        text = "<b>🆘 Support</b>\n\nClick the button below to contact us on Telegram:"
        keyboard = [
            [InlineKeyboardButton("💬 Message @babyBadhon", url="https://t.me/babyBadhon")],
            [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")


if __name__ == "__main__":
    token = os.environ.get("BOT_TOKEN") or "9158334785:AAELGGTRaONmx7vbkqENHEOEl2IAUS15Pzc"
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    app.run_polling()

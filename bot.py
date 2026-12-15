import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ================== ডাটাবেজ (রুট সার্ভিস) ==================
INFINIX_MEDIATEK = {
    "GT Series": ["Infinix GT 10 Pro", "Infinix GT 20 Pro", "Infinix GT 30", "Infinix GT 30 Pro", "Infinix GT 50 Pro"],
    "Zero Series": ["Infinix Zero", "Infinix Zero 2", "Infinix Zero 3", "Infinix Zero 4", "Infinix Zero 4 Plus", "Infinix Zero 5", "Infinix Zero 5 Pro", "Infinix Zero 8", "Infinix Zero 8i", "Infinix Zero 5G", "Infinix Zero 5G 2023", "Infinix Zero 20", "Infinix Zero 30 4G", "Infinix Zero 30 5G", "Infinix Zero 40 4G", "Infinix Zero 40 5G", "Infinix Zero Flip", "Infinix Zero Ultra", "Infinix Zero X", "Infinix Zero X Neo", "Infinix Zero X Pro"],
    "Note Series": ["Infinix Note 12", "Infinix Note 30", "Infinix Note 40", "Infinix Note 50", "Infinix Note 60"],
    "Hot Series": ["Infinix Hot 10", "Infinix Hot 20", "Infinix Hot 30", "Infinix Hot 40", "Infinix Hot 50", "Infinix Hot 60"],
    "Smart Series": ["Infinix Smart 5", "Infinix Smart 6", "Infinix Smart 7", "Infinix Smart 8", "Infinix Smart 9"]
}
INFINIX_UNISOC = {
    "Smart Series": ["Infinix Smart 6", "Infinix Smart 7", "Infinix Smart 8", "Infinix Smart 9 HD", "Infinix Smart 10"],
    "Hot Series": ["Infinix Hot 12 Play", "Infinix Hot 20 Play", "Infinix Hot 30i", "Infinix Hot 40i"]
}
TECNO_MEDIATEK = {
    "Phantom Series": ["Tecno Phantom X", "Tecno Phantom X2", "Tecno Phantom V Fold"],
    "Camon Series": ["Tecno Camon 18", "Tecno Camon 19", "Tecno Camon 20", "Tecno Camon 30", "Tecno Camon 40"],
    "Pova Series": ["Tecno Pova 2", "Tecno Pova 3", "Tecno Pova 4", "Tecno Pova 5", "Tecno Pova 6"],
    "Spark Series": ["Tecno Spark 8", "Tecno Spark 9", "Tecno Spark 10", "Tecno Spark 20", "Tecno Spark 30"]
}
TECNO_UNISOC = {
    "Spark Series": ["Tecno Spark 8C", "Tecno Spark 9T", "Tecno Spark 10C", "Tecno Spark 40C"],
    "Pop Series": ["Tecno Pop 5", "Tecno Pop 6", "Tecno Pop 7", "Tecno Pop 8"]
}
XIAOMI_GLOBAL = {
    "Xiaomi": ["Xiaomi 13", "Xiaomi 14", "Xiaomi 15", "Xiaomi 17"],
    "Redmi": ["Redmi Note 12", "Redmi Note 13", "Redmi Note 14", "Redmi 12", "Redmi 13"],
    "POCO": ["POCO F5", "POCO F6", "POCO X6 Pro", "POCO X7", "POCO M6"]
}
XIAOMI_CHINA = {
    "Xiaomi": ["Xiaomi 14 Pro", "Xiaomi 14 Ultra", "Xiaomi 15 Pro"],
    "Redmi K Series": ["Redmi K60", "Redmi K70", "Redmi K80"],
    "Redmi Note": ["Redmi Note 12 Turbo", "Redmi Note 13 Pro"]
}
XIAOMI_MIUI = {
    "Popular MIUI Models": ["Xiaomi 13", "Xiaomi 12", "Redmi Note 11", "POCO F4"]
}
MOTOROLA_PHONES = {
    "Qualcomm (Snapdragon)": ["Motorola Edge 30 Ultra", "Motorola Edge 40 Pro", "Motorola Moto G84"],
    "MediaTek": ["Motorola Edge 40", "Motorola Moto G73"]
}
SAMSUNG_PHONES = {
    "One UI 7 & Below": ["Samsung Galaxy S21", "Samsung Galaxy A73", "Samsung Galaxy A53", "Samsung Galaxy M34"],
    "Below One UI 7": ["Samsung Galaxy S20 FE", "Samsung Galaxy A52", "Samsung Galaxy M31"]
}

# ================== মেইন বট লজিক ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "✨ *WELCOME TO BADHON SERVICE* ✨\n\n"
        "🛡️ 100% Trusted & Secure\n"
        "⚡ Instant Auto Delivery\n"
        "🎧 24/7 Support Available\n\n"
        "Please select a service from below:"
    )
    keyboard = [
        [InlineKeyboardButton("📱 ROOT ANY PHONE", callback_data="root_any"), InlineKeyboardButton("💎 FF PANEL SHOP", callback_data="ff_shop")],
        [InlineKeyboardButton("💬 ROOT FEEDBACK", url="https://t.me/badhonfreepanel")],
        [InlineKeyboardButton("👤 PROFILE", callback_data="profile"), InlineKeyboardButton("🆘 SUPPORT", callback_data="support")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ================== FF PANEL SHOP লজিক ==================
    if data == "ff_shop":
        text = "✨ *SELECT YOUR PANEL TYPE* ✨\n\n💎 Premium Keys & Services\n⚡ Instant Auto Delivery\n🔒 100% Secure Payment\n\n👇 Choose a category below:"
        keyboard = [
            [InlineKeyboardButton("📁 NON ROOT PANEL ⚜️", callback_data="ff_cat_nonroot")],
            [InlineKeyboardButton("📁 ROOT PANEL ♻️", callback_data="ff_cat_root")],
            [InlineKeyboardButton("📁 Pc Panel 💻", callback_data="ff_cat_pc")],
            [InlineKeyboardButton("« Back to Menu", callback_data="main_menu")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "ff_cat_root":
        text = "♻️ *ROOT PANEL LIST* ♻️\n\nনিচের যেকোনো প্যানেলে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("🐬 Dolphin Pluse", callback_data="ff_p_dolphin"), InlineKeyboardButton("😡 Angry Mod", callback_data="ff_p_angry")],
            [InlineKeyboardButton("💥 BR Mods", callback_data="ff_p_brmods"), InlineKeyboardButton("🔨 Crack Master", callback_data="ff_p_crack")],
            [InlineKeyboardButton("⚡ Rapid Core", callback_data="ff_p_rapid"), InlineKeyboardButton("⚔️ Hex Blade", callback_data="ff_p_hex")],
            [InlineKeyboardButton("👻 Unseen Mods", callback_data="ff_p_unseen"), InlineKeyboardButton("🤖 Zytron Pro", callback_data="ff_p_zytron")],
            [InlineKeyboardButton("« Back to Shop", callback_data="ff_shop")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "ff_cat_nonroot":
        text = "⚜️ *NON ROOT PANEL LIST* ⚜️\n\nনিচের যেকোনো প্যানেলে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("💧 Drip Client", callback_data="ff_p_dripclient"), InlineKeyboardButton("🕸️ Drip Wire", callback_data="ff_p_dripwire")],
            [InlineKeyboardButton("👻 PhanTom", callback_data="ff_p_phantom"), InlineKeyboardButton("⚡ Rezzy Mod", callback_data="ff_p_rezzy")],
            [InlineKeyboardButton("🎮 HG Cheats", callback_data="ff_p_hgcheats"), InlineKeyboardButton("👑 Prime Mod", callback_data="ff_p_primemod")],
            [InlineKeyboardButton("« Back to Shop", callback_data="ff_shop")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "ff_cat_pc":
        text = "💻 *PC PANEL LIST* 💻\n\nনিচের যেকোনো প্যানেলে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("💥 BR Mods", callback_data="ff_p_pcbrmods"), InlineKeyboardButton("🎯 Dustu Aimkill", callback_data="ff_p_dustu")],
            [InlineKeyboardButton("🔥 Badhon Mods", callback_data="ff_p_badhon")],
            [InlineKeyboardButton("« Back to Shop", callback_data="ff_shop")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    # FF Panel Prices
    elif data.startswith("ff_p_"):
        panel_name = ""
        price_list = ""
        back_cat = "ff_shop"
        
        if data == "ff_p_dolphin": panel_name, price_list, back_cat = "DOLPHIN PLUSE", "7 Days - 500 Tk\n15 Days - 900 Tk\n31 Days - 1500 Tk", "ff_cat_root"
        elif data == "ff_p_angry": panel_name, price_list, back_cat = "ANGRY MOD", "1 Day - 70 Tk\n7 Days - 300 Tk\n15 Days - 500 Tk\n30 Days - 800 Tk", "ff_cat_root"
        elif data == "ff_p_brmods": panel_name, price_list, back_cat = "BR MODS", "1 Day - 50 Tk\n10 Days - 380 Tk\n30 Days - 760 Tk", "ff_cat_root"
        elif data == "ff_p_crack": panel_name, price_list, back_cat = "CRACK MASTER", "1 Day - 50 Tk\n3 Days - 100 Tk\n7 Days - 190 Tk\n15 Days - 320 Tk\n30 Days - 450 Tk", "ff_cat_root"
        elif data == "ff_p_rapid": panel_name, price_list, back_cat = "RAPID CORE", "1 Day - 40 Tk\n7 Days - 190 Tk\n14 Days - 280 Tk\n30 Days - 460 Tk", "ff_cat_root"
        elif data == "ff_p_hex": panel_name, price_list, back_cat = "HEX BLADE", "1 Day - 100 Tk\n7 Days - 240 Tk\n10 Days - 290 Tk\n15 Days - 430 Tk\n30 Days - 580 Tk", "ff_cat_root"
        elif data == "ff_p_unseen": panel_name, price_list, back_cat = "UNSEEN MODS", "1 Day - 65 Tk\n3 Days - 150 Tk\n7 Days - 380 Tk\n21 Days - 1000 Tk", "ff_cat_root"
        elif data == "ff_p_zytron": panel_name, price_list, back_cat = "ZYTRON PRO", "1 Day - 70 Tk\n7 Days - 300 Tk\n15 Days - 501 Tk\n31 Days - 800 Tk", "ff_cat_root"
        elif data == "ff_p_dripclient": panel_name, price_list, back_cat = "DRIP CLIENT", "1 Day - 30 Tk\n3 Days - 70 Tk\n7 Days - 140 Tk\n15 Days - 400 Tk\n30 Days - 430 Tk", "ff_cat_nonroot"
        elif data == "ff_p_dripwire": panel_name, price_list, back_cat = "DRIP WIRE", "6 Hours - 30 Tk\n12 Hours - 52 Tk\n24 Hours - 90 Tk\n7 Days - 340 Tk\n30 Days - 850 Tk", "ff_cat_nonroot"
        elif data == "ff_p_phantom": panel_name, price_list, back_cat = "PHANTOM", "3 Hours - 45 Tk\n6 Hours - 71 Tk\n12 Hours - 95 Tk\n1 Day - 111 Tk", "ff_cat_nonroot"
        elif data == "ff_p_rezzy": panel_name, price_list, back_cat = "REZZY MOD", "1 Hour - 10 Tk\n2 Hours - 25 Tk\n6 Hours - 45 Tk\n12 Hours - 120 Tk\n1 Day - 155 Tk\n3 Days - 430 Tk\n7 Days - 590 Tk", "ff_cat_nonroot"
        elif data == "ff_p_hgcheats": panel_name, price_list, back_cat = "HG CHEATS", "1 Day - 68 Tk\n7 Days - 170 Tk\n10 Days - 255 Tk\n30 Days - 383 Tk", "ff_cat_nonroot"
        elif data == "ff_p_primemod": panel_name, price_list, back_cat = "PRIME MOD", "1 Day - 43 Tk\n3 Days - 130 Tk\n7 Days - 255 Tk\n10 Days - (Coming Soon)", "ff_cat_nonroot"
        elif data == "ff_p_pcbrmods": panel_name, price_list, back_cat = "PC BR MODS", "7 Days - 500 Tk\n30 Days - 1200 Tk", "ff_cat_pc"
        elif data == "ff_p_dustu": panel_name, price_list, back_cat = "DUSTU AIMKILL", "7 Days - 500 Tk\n30 Days - 1200 Tk", "ff_cat_pc"
        elif data == "ff_p_badhon": panel_name, price_list, back_cat = "BADHON MODS", "7 Days - 400 Tk\n30 Days - 1000 Tk", "ff_cat_pc"
        
        text = f"💎 *{panel_name}* 💎\n\n*Price List:*\n{price_list}\n\nকিনতে চাইলে নিচের বাটনে ক্লিক করুন:"
        keyboard = [
            [InlineKeyboardButton("🛒 Contact Admin to Buy", url="https://t.me/babyBadhon")],
            [InlineKeyboardButton("« Back", callback_data=back_cat)]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    # ================== ROOT SERVICE লজিক ==================
    elif data == "root_any":
        text = "*Select your phone brand:*"
        keyboard = [
            [InlineKeyboardButton("Infinix", callback_data="brand_infinix"), InlineKeyboardButton("Tecno", callback_data="brand_tecno")],
            [InlineKeyboardButton("Xiaomi", callback_data="brand_xiaomi"), InlineKeyboardButton("Motorola", callback_data="brand_motorola")],
            [InlineKeyboardButton("Samsung", callback_data="brand_samsung")],
            [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "main_menu":
        await start(update, context)

    elif data == "brand_infinix":
        text = "*Select Infinix Processor:*"
        keyboard = [[InlineKeyboardButton("MediaTek", callback_data="inf_mtk")], [InlineKeyboardButton("Unisoc", callback_data="inf_unisoc")], [InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "inf_mtk":
        text = "*Infinix MediaTek Section:*"
        keyboard = [[InlineKeyboardButton("PC", callback_data="inf_mtk_pc"), InlineKeyboardButton("Without PC", callback_data="inf_mtk_nopc")], [InlineKeyboardButton("⬅️ Back", callback_data="brand_infinix")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "inf_unisoc":
        text = "*Infinix Unisoc Section (Only PC):*"
        keyboard = [[InlineKeyboardButton("PC", callback_data="inf_uni_pc")], [InlineKeyboardButton("⬅️ Back", callback_data="brand_infinix")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data in ["inf_mtk_pc", "inf_mtk_nopc"]:
        mode = "pc" if data == "inf_mtk_pc" else "nopc"
        keyboard = []
        for series, models in INFINIX_MEDIATEK.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_{mode}_inf")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="inf_mtk")])
        await query.edit_message_text("*Select your model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "inf_uni_pc":
        keyboard = []
        for series, models in INFINIX_UNISOC.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_pc_inf")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="inf_unisoc")])
        await query.edit_message_text("*Select your model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "brand_tecno":
        text = "*Select Tecno Processor:*"
        keyboard = [[InlineKeyboardButton("MediaTek", callback_data="tec_mtk")], [InlineKeyboardButton("Unisoc", callback_data="tec_unisoc")], [InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "tec_mtk":
        text = "*Tecno MediaTek Section:*"
        keyboard = [[InlineKeyboardButton("PC", callback_data="tec_mtk_pc"), InlineKeyboardButton("Without PC", callback_data="tec_mtk_nopc")], [InlineKeyboardButton("⬅️ Back", callback_data="brand_tecno")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "tec_unisoc":
        text = "*Tecno Unisoc Section:*"
        keyboard = [[InlineKeyboardButton("Unisoc (1400 TK)", callback_data="tec_uni_pc")], [InlineKeyboardButton("⬅️ Back", callback_data="brand_tecno")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data in ["tec_mtk_pc", "tec_mtk_nopc"]:
        mode = "pc" if data == "tec_mtk_pc" else "nopc"
        keyboard = []
        for series, models in TECNO_MEDIATEK.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_{mode}_tec")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="tec_mtk")])
        await query.edit_message_text("*Select your model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "tec_uni_pc":
        keyboard = []
        for series, models in TECNO_UNISOC.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_pc_tec")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="tec_unisoc")])
        await query.edit_message_text("*Select your model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "brand_xiaomi":
        text = "*Xiaomi Section:*"
        keyboard = [[InlineKeyboardButton("PC", callback_data="xi_pc"), InlineKeyboardButton("Without PC", callback_data="xi_nopc")], [InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "xi_pc":
        text = "*Select Region for PC:*"
        keyboard = [[InlineKeyboardButton("Global", callback_data="xi_pc_global"), InlineKeyboardButton("Chinese", callback_data="xi_china")], [InlineKeyboardButton("MIUI", callback_data="xi_miui")], [InlineKeyboardButton("⬅️ Back", callback_data="brand_xiaomi")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "xi_nopc":
        keyboard = []
        for series, models in XIAOMI_GLOBAL.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_nopc_xi_global")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="brand_xiaomi")])
        await query.edit_message_text("*Select Global Model (Without PC):*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "xi_pc_global":
        keyboard = []
        for series, models in XIAOMI_GLOBAL.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_pc_xi_global")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="xi_pc")])
        await query.edit_message_text("*Select Global Model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "xi_china":
        keyboard = []
        for series, models in XIAOMI_CHINA.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data="item_model_pc_xi_china")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="xi_pc")])
        await query.edit_message_text("*Chinese Variant (Only PC):*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "xi_miui":
        keyboard = []
        for series, models in XIAOMI_MIUI.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data="item_model_pc_xi_miui")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="xi_pc")])
        await query.edit_message_text("*Select MIUI Model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "brand_motorola":
        text = "*Select Motorola Option:*"
        keyboard = [[InlineKeyboardButton("Country Lock (1500 TK)", callback_data="moto_lock")], [InlineKeyboardButton("No Lock (1000 TK)", callback_data="moto_nolock")], [InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data in ["moto_lock", "moto_nolock"]:
        mode = "lock" if data == "moto_lock" else "nolock"
        keyboard = []
        for series, models in MOTOROLA_PHONES.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_{mode}_moto")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="brand_motorola")])
        await query.edit_message_text("*Select your model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "brand_samsung":
        text = "*Samsung Section:*"
        keyboard = [[InlineKeyboardButton("PC", callback_data="sam_pc"), InlineKeyboardButton("Without PC", callback_data="sam_nopc")], [InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data in ["sam_pc", "sam_nopc"]:
        mode = "pc" if data == "sam_pc" else "nopc"
        keyboard = []
        for series, models in SAMSUNG_PHONES.items():
            for model in models:
                keyboard.append([InlineKeyboardButton(model, callback_data=f"item_{model}_{mode}_sam")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="brand_samsung")])
        await query.edit_message_text("*Select your model:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data.startswith("item_"):
        parts = data.split("_")
        if "inf" in parts:
            price = "1000 TK (PC)" if "pc" in parts else "1100 TK (Without PC)"
            model_name = " ".join([p for p in parts if p not in ["item", "pc", "nopc", "inf"]])
            text = f"*Phone:* {model_name}\n*Service:* Infinix Unlock + Root\n*Price:* {price}\n\n*Contact us by clicking the button below.*"
        elif "tec" in parts:
            price = "1000 TK (PC)" if "pc" in parts else "1100 TK (Without PC)"
            if "uni" in parts: price = "1400 TK (Unisoc)"
            model_name = " ".join([p for p in parts if p not in ["item", "pc", "nopc", "tec"]])
            text = f"*Phone:* {model_name}\n*Service:* Tecno Unlock + Root\n*Price:* {price}\n\n*Contact us by clicking the button below.*"
        elif "xi" in parts:
            if "global" in parts: price = "1200 TK (Global MIUI)" if "pc" in parts else "2000 TK (Global HyperOS)"
            elif "china" in parts: price = "2600 TK (Chinese)"
            else: price = "1200 TK (MIUI)"
            model_name = " ".join([p for p in parts if p not in ["item", "pc", "nopc", "xi", "global", "china", "miui"]])
            text = f"*Phone:* {model_name}\n*Service:* Xiaomi Unlock + Root\n*Price:* {price}\n\n*Contact us by clicking the button below.*"
        elif "moto" in parts:
            price = "1500 TK (Country Lock)" if "lock" in parts else "1000 TK (No Lock)"
            model_name = " ".join([p for p in parts if p not in ["item", "lock", "nolock", "moto"]])
            text = f"*Phone:* {model_name}\n*Service:* Motorola Unlock + Root\n*Price:* {price}\n\n*Contact us by clicking the button below.*"
        elif "sam" in parts:
            price = "1200 TK (With PC)" if "pc" in parts else "1500 TK (Without PC)"
            model_name = " ".join([p for p in parts if p not in ["item", "pc", "nopc", "sam"]])
            text = f"*Phone:* {model_name}\n*Service:* Samsung Unlock + Root\n*Price:* {price}\n\n*Contact us by clicking the button below.*"
        
        keyboard = [[InlineKeyboardButton("💬 Contact Admin (Nock)", url="https://t.me/babyBadhon")], [InlineKeyboardButton("⬅️ Back", callback_data="root_any")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "profile":
        user = query.from_user
        text = f"*👤 YOUR PROFILE*\n\n*Name:* {user.full_name}\n*Username:* @{user.username if user.username else 'N/A'}\n*User ID:* `{user.id}`"
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]), parse_mode="Markdown")
    
    elif data == "support":
        text = "*🆘 Support*\n\nClick the button below to contact us on Telegram:"
        keyboard = [[InlineKeyboardButton("💬 Message @babyBadhon", url="https://t.me/babyBadhon")], [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

if __name__ == '__main__':
    TOKEN = "9158334785:AAELGGTRaONmx7vbkqENHEOEl2IAUS15Pzc"
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    app.run_polling()

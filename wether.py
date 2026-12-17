from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

TOKEN = "9089625194:AAETZ6tzOELsF92lP5IHnWIhAuR-Lyr8unw"

SHAHARLAR = {
    "Toshkent": {
        "harorat": 3,
        "holat": "yomg‘irli",
        "shamol": "4 m/s",
        "yogin_ehtimoli": 70,
        "prognoz": [
            "Chor: +5° yomg‘ir",
            "Pay: +8° bulutli",
            "Jum: +11° quyoshli",
        ],
    },
    "Samarqand": {
        "harorat": 6,
        "holat": "bulutli",
        "shamol": "5 m/s",
        "yogin_ehtimoli": 30,
        "prognoz": [
            "Chor: +7° bulutli",
            "Pay: +10° quyoshli",
            "Jum: +12° ochiq",
        ],
    },
    "Buxoro": {
        "harorat": 9,
        "holat": "quyoshli",
        "shamol": "3 m/s",
        "yogin_ehtimoli": 10,
        "prognoz": [
            "Chor: +10° quyoshli",
            "Pay: +12° ochiq",
            "Jum: +13° bulutli",
        ],
    },
}

# foydalanuvchi tanlagan shahar: user_id -> shahar_nomi
FOYDALANUVCHI_SHAHAR = {}


def shahar_ol(uid: int) -> str:
    return FOYDALANUVCHI_SHAHAR.get(uid, "Toshkent")


def kiyim_maslahati(harorat: int, yogin_ehtimoli: int, holat: str) -> str:
    maslahatlar = []
    if harorat <= 5:
        maslahatlar.append("issiq kurtka")
    elif harorat <= 14:
        maslahatlar.append("yengil kurtka yoki sviter")
    else:
        maslahatlar.append("yengil kiyim")

    if yogin_ehtimoli >= 50 or "yomg‘ir" in holat.lower() or "qor" in holat.lower():
        maslahatlar.append("soyabon oling")

    return "Maslahat: " + " va ".join(maslahatlar) + "."


def shahar_klaviaturasi() -> InlineKeyboardMarkup:
    qator1 = [
        InlineKeyboardButton("Toshkent", callback_data="city_Toshkent"),
        InlineKeyboardButton("Samarqand", callback_data="city_Samarqand"),
    ]
    qator2 = [
        InlineKeyboardButton("Buxoro", callback_data="city_Buxoro"),
    ]
    return InlineKeyboardMarkup([qator1, qator2])


def shahar_ozgartirish_tugmasi() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Shaharni o‘zgartirish", callback_data="change_city")]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    shahar = shahar_ol(update.effective_user.id)
    await update.message.reply_text(
        f"Ob-havo maslahatchisi botiga xush kelibsiz!\n"
        f"Joriy shahar: {shahar}\n"
        "Buyruqlar: /hozir, /prognoz, /shahar"
    )


async def shahar_buyruq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Shaharni tanlang:",
        reply_markup=shahar_klaviaturasi(),
    )


async def hozir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    shahar = shahar_ol(update.effective_user.id)
    d = SHAHARLAR[shahar]
    belgi = "+" if d["harorat"] > 0 else ""

    matn = (
        f"Xayrli tong! {shahar}:\n"
        f"{belgi}{d['harorat']}°C, shamol {d['shamol']}, "
        f"yog‘in ehtimoli {d['yogin_ehtimoli']}%\n\n"
        f"{kiyim_maslahati(d['harorat'], d['yogin_ehtimoli'], d['holat'])}"
    )
    await update.message.reply_text(matn, reply_markup=shahar_ozgartirish_tugmasi())


async def prognoz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    shahar = shahar_ol(update.effective_user.id)
    d = SHAHARLAR[shahar]
    matn = f"{shahar} (3 kunlik prognoz):\n" + "\n".join(d["prognoz"])
    await update.message.reply_text(matn, reply_markup=shahar_ozgartirish_tugmasi())


async def tugmalar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    data = query.data
    if data == "change_city":
        await query.edit_message_text(
            "Shaharni tanlang:",
            reply_markup=shahar_klaviaturasi(),
        )
    elif data.startswith("city_"):
        tanlangan = data.replace("city_", "", 1)
        FOYDALANUVCHI_SHAHAR[uid] = tanlangan
        await query.edit_message_text(
            f"Shahar tanlandi: {tanlangan}.\n"
            "Endi /hozir yoki /prognoz buyrug‘ini bosing."
        )


app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("shahar", shahar_buyruq))
app.add_handler(CommandHandler("hozir", hozir))
app.add_handler(CommandHandler("prognoz", prognoz))
app.add_handler(CallbackQueryHandler(tugmalar, pattern="^(city_|change_city)"))

print("Ob-havo maslahatchisi boti ishga tushdi...")
app.run_polling()
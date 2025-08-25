import json
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ConversationHandler, ContextTypes, filters

# Bosqichlar
SOAT_TANLASH, VAQT_TANLASH = range(2)

# Soatlar va vaqtlar
soatlar = [["1", "2", "3"]]
vaqtlar = ["16:00", "17:00", "18:00", "19:00", "20:00", "21:00", "22:00", "23:00", "00:00"]

# JSON fayl nomi
DB_FILE = "db.json"

# JSON dan o‘qish
def load_db():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return []

# JSON ga yozish
def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)

# Start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Necha soatga band qilmoqchisiz?", reply_markup=ReplyKeyboardMarkup(soatlar, one_time_keyboard=True, resize_keyboard=True))
    return SOAT_TANLASH

# Soat tanlangandan keyin
async def choose_soat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["soat"] = update.message.text
    await update.message.reply_text("Iltimos, vaqtni tanlang:", reply_markup=ReplyKeyboardMarkup([vaqtlar[i:i+3] for i in range(0, len(vaqtlar), 3)], one_time_keyboard=True, resize_keyboard=True))
    return VAQT_TANLASH

# Vaqt tanlangandan keyin
async def choose_vaqt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tanlangan_vaqt = update.message.text
    data = load_db()

    # Vaqt band qilinganmi tekshiramiz
    if any(entry["vaqt"] == tanlangan_vaqt for entry in data):
        await update.message.reply_text(f"{tanlangan_vaqt} vaqt allaqachon band qilingan. Iltimos, boshqa vaqt tanlang.")
        return ConversationHandler.END

    yangi_kirish = {
        "chat_id": update.effective_chat.id,
        "soat": context.user_data["soat"],
        "vaqt": tanlangan_vaqt
    }
    data.append(yangi_kirish)
    save_db(data)

    await update.message.reply_text(f"{tanlangan_vaqt} vaqti {context.user_data['soat']} soatga band qilindi. Rahmat!")
    return ConversationHandler.END

# Bekor qilish
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bekor qilindi.")
    return ConversationHandler.END

# Main funksiyasi
def main():
    TOKEN = "Enter_Your_Token"  # <-- Bu yerga o'zingizning tokeningizni yozing
    app = ApplicationBuilder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            SOAT_TANLASH: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_soat)],
            VAQT_TANLASH: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_vaqt)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    app.run_polling()

if __name__ == "__main__":
    main()

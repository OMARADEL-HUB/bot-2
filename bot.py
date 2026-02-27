from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

TOKEN = "8750538202:AAE2s7WbP5P6sMDQ7AETZ8ix_Pjw-OQ4CNw"
MY_CHAT_ID = 702156150

CHOOSING, PHONE, PROBLEM = range(3)

# زرار البداية
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["طلب تجديد الباقة"],
        ["طلب إضافة دقائق"],
        ["يوجد مشكلة"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "اختر الخدمة المطلوبة 👇",
        reply_markup=reply_markup
    )
    return CHOOSING

# اختيار الخدمة
async def choose_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    context.user_data["service"] = choice

    await update.message.reply_text(
        "اكتب رقم الموبايل:",
        reply_markup=ReplyKeyboardRemove()
    )

    if choice == "يوجد مشكلة":
        return PHONE
    else:
        return PHONE

# استلام رقم الموبايل
async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text

    if not phone.isdigit():
        await update.message.reply_text("❌ اكتب رقم صحيح أرقام فقط.")
        return PHONE

    context.user_data["phone"] = phone

    if context.user_data["service"] == "يوجد مشكلة":
        await update.message.reply_text("اكتب نوع المشكلة:")
        return PROBLEM
    else:
        message = (
            f"📩 طلب جديد\n\n"
            f"📌 الخدمة: {context.user_data['service']}\n"
            f"📞 رقم الموبايل: {phone}"
        )

        await context.bot.send_message(chat_id=MY_CHAT_ID, text=message)
        await update.message.reply_text("✅ تم إرسال طلبك بنجاح.")

        return ConversationHandler.END

# استلام المشكلة
async def get_problem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    problem = update.message.text

    message = (
        f"🚨 شكوى جديدة\n\n"
        f"📞 رقم الموبايل: {context.user_data['phone']}\n"
        f"🛠 نوع المشكلة:\n{problem}"
    )

    await context.bot.send_message(chat_id=MY_CHAT_ID, text=message)
    await update.message.reply_text("✅ تم إرسال شكواك بنجاح.")

    return ConversationHandler.END

# إلغاء
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("تم الإلغاء.")
    return ConversationHandler.END

app = ApplicationBuilder().token(TOKEN).build()

conv_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        CHOOSING: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_service)],
        PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
        PROBLEM: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_problem)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)

app.add_handler(conv_handler)

print("Bot is running...")
app.run_polling()

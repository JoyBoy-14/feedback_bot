from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
import time

TOKEN = "8477145481:AAEEwZz-j4xkkX3zh77iUcTtTIkpMq0XhEY"
CHANNEL_ID = "@rdfeedback"
CHANNEL_LINK = "https://t.me/@rdfeedback"
ADMIN_ID = 760718566  # твой chat_id

BAD_WORDS = ["хуй","пизд","еба","бля","сука","нах","гандон","мраз","твар","шлюх","дебил","уеб","ебан", "мусор", "говно", "далбаеб", "гей", "педик", "херня", "хуйня", "дерьмо"]

last_message_time = {}

def contains_bad_words(text: str) -> bool:
    text = text.lower()
    return any(word in text for word in BAD_WORDS)

def is_spam(user_id):
    now = time.time()
    if user_id in last_message_time:
        if now - last_message_time[user_id] < 5:
            return True
    last_message_time[user_id] = now
    return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Ассаламу Алейкум!\n\n"
       "Пожалуйста опишите уроки Раббимова Далера\n"
       "Можете сказать, что вам нравится, что можно добавить и что убрать в процессе уроков\n" 
       "и не забудьте свои впечатления от уроков\n" 
       "(только честно) 😄\n\n"
        "После этого выберите оценку ⭐"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if is_spam(user_id):
        await update.message.reply_text("Вау, притормозите. Обдумайте и напишете ещё один отзыв позже (через 10 минут)")
        return

    if contains_bad_words(text):
        await update.message.reply_text("Пожалуйста, без мата (Keep it halal) 🤐")
        return

    context.user_data["review_text"] = text

    keyboard = [
        [
            InlineKeyboardButton("⭐", callback_data="1"),
            InlineKeyboardButton("⭐⭐", callback_data="2"),
            InlineKeyboardButton("⭐⭐⭐", callback_data="3"),
        ],
        [
            InlineKeyboardButton("⭐⭐⭐⭐", callback_data="4"),
            InlineKeyboardButton("⭐⭐⭐⭐⭐", callback_data="5"),
        ],
    ]

    await update.message.reply_text(
        "Спасибо! Теперь пожалуйста поставьте свою честную оценку урокам:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

async def handle_rating(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    rating = query.data
    review_text = context.user_data.get("review_text", "")
    user_id = query.from_user.id

    post = f"{review_text}\n\nОценка: {'⭐'*int(rating)}"

    # Кнопки модерации для админа
    admin_keyboard = [
        [
            InlineKeyboardButton("✅ Опубликовать", callback_data=f"approve|{user_id}|{rating}"),
            InlineKeyboardButton("❌ Отклонить", callback_data="reject"),
        ]
    ]

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"Новый отзыв на модерацию:\n\n{post}",
        reply_markup=InlineKeyboardMarkup(admin_keyboard),
    )

    await query.edit_message_text("Спасибо большое! Ваш отзыв скоро будет опубликован 🙌")

async def handle_moderation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data.startswith("approve"):
        _, user_id, rating = data.split("|")
        text = query.message.text.split("\n\n",1)[1]

        post = f"📝 Новый анонимный отзыв\n\n{text}"

        await context.bot.send_message(chat_id=CHANNEL_ID, text=post)

        await query.edit_message_text("Опубликовано ✅")

        await context.bot.send_message(
            chat_id=int(user_id),
            text=f"🙏 Благодарю за ваш отклик! \n\nМожете посмотреть также и другие отзывы в моём канале:\n{CHANNEL_LINK}",
        )

    elif data == "reject":
        await query.edit_message_text("Отзыв отклонён ❌")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.add_handler(CallbackQueryHandler(handle_rating, pattern="^[1-5]$"))
app.add_handler(CallbackQueryHandler(handle_moderation, pattern="^(approve|reject)"))

app.run_polling()
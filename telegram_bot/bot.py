import logging
import random
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler, ContextTypes

from config import Config
from utils.logger import setup_logger
from utils.error_handler import error_handler

# Настройка состояний
WAITING_FOR_QUIZ_ANSWER, WAITING_FOR_GUESS = range(2)

# Клавиатуры
def get_main_keyboard():
    keyboard = [
        ["📰 Новости", "🎮 Игры"],
        ["📊 Инфо", "🆘 Помощь"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_news_keyboard():
    keyboard = [
        ["🔬 Технологии", "🏈 Спорт"],
        ["🎬 Развлечения", "🌍 Мировые"],
        ["↩️ Назад"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_games_keyboard():
    keyboard = [
        ["🎯 Викторина", "🔢 Угадай число"],
        ["🎲 Случайное число", "↩️ Назад"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# Обработчики команд
async def start_private(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    welcome_text = f"""
    👋 Привет, {user.first_name}!

    🤖 Я простой Telegram бот

    📰 **Новости** - интересные статьи
    🎮 **Игры** - викторины и игры
    📊 **Инфо** - информация о боте

    Выберите действие ниже 👇
    """
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=get_main_keyboard(),
        parse_mode='Markdown'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
    📖 **Помощь по боту**

    **Основные команды:**
    /start - Начать работу
    /help - Помощь
    /info - Информация

    **Функции:**
    • Новости по категориям
    • Мини-игры
    • Викторины
    """
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    info_text = """
    ℹ️ **Информация о боте**

    **Версия:** 1.0
    **Статус:** Активен
    **База данных:** Не используется
    **Канал:** Подключен

    Простой и функциональный бот!
    """
    
    await update.message.reply_text(info_text, parse_mode='Markdown')

# Обработка сообщений
async def handle_private_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user
    
    if text == "📰 Новости":
        await update.message.reply_text(
            "📰 Выберите категорию новостей:",
            reply_markup=get_news_keyboard()
        )
    
    elif text == "🎮 Игры":
        await update.message.reply_text(
            "🎮 Выберите игру:",
            reply_markup=get_games_keyboard()
        )
    
    elif text == "📊 Инфо":
        await info_command(update, context)
    
    elif text == "🆘 Помощь":
        await help_command(update, context)
    
    elif text in ["🔬 Технологии", "🏈 Спорт", "🎬 Развлечения", "🌍 Мировые"]:
        # Мок-новости вместо API
        news_items = [
            "🚀 Новые технологии искусственного интеллекта меняют мир",
            "🏆 Спортивные события этой недели",
            "🎬 Новинки кино и сериалов",
            "🌍 Важные мировые события"
        ]
        
        news_map = {
            "🔬 Технологии": news_items[0],
            "🏈 Спорт": news_items[1],
            "🎬 Развлечения": news_items[2],
            "🌍 Мировые": news_items[3]
        }
        
        await update.message.reply_text(
            f"📰 **{text}**\n\n{news_map[text]}\n\n📎 Источник: пример новости",
            parse_mode='Markdown'
        )
    
    elif text == "🎯 Викторина":
        questions = [
            {
                "question": "Столица Франции?", 
                "answer": "Париж",
                "options": ["Лондон", "Париж", "Берлин", "Мадрид"]
            },
            {
                "question": "Сколько планет в Солнечной системе?", 
                "answer": "8",
                "options": ["7", "8", "9", "10"]
            }
        ]
        
        question_data = random.choice(questions)
        context.user_data['quiz'] = question_data
        
        options_text = "\n".join([f"{i+1}. {opt}" for i, opt in enumerate(question_data['options'])])
        
        await update.message.reply_text(
            f"🎯 **Викторина**\n\n{question_data['question']}\n\n{options_text}\n\n"
            f"Отправьте номер правильного ответа (1-4):",
            parse_mode='Markdown',
            reply_markup=ReplyKeyboardRemove()
        )
        return WAITING_FOR_QUIZ_ANSWER
    
    elif text == "🔢 Угадай число":
        secret_number = random.randint(1, 20)
        context.user_data['secret_number'] = secret_number
        context.user_data['attempts'] = 0
        
        await update.message.reply_text(
            "🎮 Я загадал число от 1 до 20! Попробуй угадать:",
            reply_markup=ReplyKeyboardRemove()
        )
        return WAITING_FOR_GUESS
    
    elif text == "🎲 Случайное число":
        random_num = random.randint(1, 100)
        await update.message.reply_text(f"🎲 Случайное число: **{random_num}**", parse_mode='Markdown')
    
    elif text == "↩️ Назад":
        await update.message.reply_text(
            "Главное меню:",
            reply_markup=get_main_keyboard()
        )
    
    else:
        await update.message.reply_text(
            "Используйте клавиатуру для навигации 👇",
            reply_markup=get_main_keyboard()
        )

# Обработчики диалогов
async def handle_quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        answer_num = int(update.message.text)
        quiz_data = context.user_data.get('quiz', {})
        options = quiz_data.get('options', [])
        
        if 1 <= answer_num <= len(options):
            user_answer = options[answer_num - 1]
            correct_answer = quiz_data.get('answer')
            
            if user_answer == correct_answer:
                response = f"🎉 **Правильно!**\n\nВерный ответ: {correct_answer}"
            else:
                response = f"❌ **Неправильно!**\n\nПравильный ответ: {correct_answer}"
        else:
            response = "❌ Пожалуйста, введите число от 1 до 4"
            
        await update.message.reply_text(
            response,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
        return ConversationHandler.END
        
    except ValueError:
        await update.message.reply_text(
            "❌ Пожалуйста, введите число от 1 до 4",
            reply_markup=get_main_keyboard()
        )
        return ConversationHandler.END

async def handle_number_guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        guess = int(update.message.text)
        secret_number = context.user_data.get('secret_number')
        attempts = context.user_data.get('attempts', 0) + 1
        context.user_data['attempts'] = attempts
        
        if guess == secret_number:
            await update.message.reply_text(
                f"🎉 **Победа!** Ты угадал число {secret_number} за {attempts} попыток!",
                reply_markup=get_main_keyboard()
            )
            return ConversationHandler.END
        elif guess < secret_number:
            await update.message.reply_text("📈 Больше! Попробуй еще:")
        else:
            await update.message.reply_text("📉 Меньше! Попробуй еще:")
            
    except ValueError:
        await update.message.reply_text("❌ Пожалуйста, введите число!")

async def cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Диалог отменен.",
        reply_markup=get_main_keyboard()
    )
    return ConversationHandler.END

# Основная функция
def main():
    # Настройка логгирования
    logger = setup_logger()
    
    # Создание приложения
    application = Application.builder().token(Config.BOT_TOKEN).build()
    
    # Обработчики ошибок
    application.add_error_handler(error_handler)
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start_private))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("info", info_command))
    
    # ConversationHandler для диалогов
    conv_handler = ConversationHandler(
        entry_points=[
            MessageHandler(filters.TEXT & filters.Regex("🎯 Викторина"), 
                          lambda u, c: WAITING_FOR_QUIZ_ANSWER),
            MessageHandler(filters.TEXT & filters.Regex("🔢 Угадай число"), 
                          lambda u, c: WAITING_FOR_GUESS)
        ],
        states={
            WAITING_FOR_QUIZ_ANSWER: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_quiz_answer)
            ],
            WAITING_FOR_GUESS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_number_guess)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_conversation)]
    )
    application.add_handler(conv_handler)
    
    # Обработчики текстовых сообщений
    application.add_handler(MessageHandler(
        filters.TEXT & filters.ChatType.PRIVATE,
        handle_private_message
    ))
    
    # Запуск бота
    logger.info("Бот запущен без базы данных!")
    print("=" * 50)
    print("✅ Бот успешно запущен (без базы данных)!")
    print("📱 Напишите боту в Telegram: /start")
    print("🛑 Для остановки нажмите Ctrl+C")
    print("=" * 50)
    
    application.run_polling()

if __name__ == "__main__":
    main()
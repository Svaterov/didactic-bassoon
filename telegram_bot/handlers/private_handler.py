import logging
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from states.user_states import *
from keyboards.keyboards import *
from services.mistral_client import MistralClient
from services.api_client import NewsAPIClient
from database.db_handler import DatabaseHandler
import random

logger = logging.getLogger(__name__)

async def handle_private_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user
    
    if text == "📰 Последние новости":
        await update.message.reply_text(
            "Выберите категорию новостей:",
            reply_markup=get_news_keyboard()
        )
    
    elif text == "🎮 Игры":
        await update.message.reply_text(
            "Выберите игру:",
            reply_markup=get_games_keyboard()
        )
    
    elif text == "💬 Поговорить с ИИ":
        await update.message.reply_text(
            "Задайте ваш вопрос ИИ. Для отмены напишите /cancel",
            reply_markup=remove_keyboard()
        )
        return WAITING_FOR_QUESTION
    
    elif text == "📊 Статистика":
        db = DatabaseHandler()
        session = db.get_session()
        try:
            user_data = session.query(User).filter_by(user_id=user.id).first()
            if user_data:
                stats_text = f"""
                📊 **Ваша статистика:**

                👤 Имя: {user_data.first_name or 'Не указано'}
                📅 Зарегистрирован: {user_data.created_at.strftime('%d.%m.%Y')}
                """
                await update.message.reply_text(stats_text, parse_mode='Markdown')
            else:
                await update.message.reply_text("Статистика не найдена.")
        finally:
            session.close()
    
    elif text == "🆘 Помощь":
        await update.message.reply_text(
            "Для получения помощи используйте команду /help",
            reply_markup=get_main_keyboard()
        )
    
    elif text in ["🔬 Технологии", "🏈 Спорт", "🎬 Развлечения", "🏥 Здоровье"]:
        category_map = {
            "🔬 Технологии": "technology",
            "🏈 Спорт": "sports", 
            "🎬 Развлечения": "entertainment",
            "🏥 Здоровье": "health"
        }
        
        category = category_map[text]
        news_client = NewsAPIClient()
        news = news_client.get_top_news(category=category)
        
        if news:
            for article in news[:2]:
                message = f"**{article['title']}**\n\n{article['description']}\n\n[Читать далее]({article['url']})"
                await update.message.reply_text(message, parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ Не удалось загрузить новости. Попробуйте позже.")
    
    elif text == "🎯 Викторина":
        questions = [
            {"question": "Столица Франции?", "answer": "Париж"},
            {"question": "Сколько планет в Солнечной системе?", "answer": "8"},
        ]
        
        question = random.choice(questions)
        context.user_data['quiz_answer'] = question['answer']
        
        await update.message.reply_text(
            f"🎯 **Викторина**:\n\n{question['question']}",
            parse_mode='Markdown'
        )
    
    elif text == "🔢 Угадай число":
        secret_number = random.randint(1, 10)
        context.user_data['secret_number'] = secret_number
        context.user_data['attempts'] = 0
        
        await update.message.reply_text(
            "🎮 Я загадал число от 1 до 10. Попробуй угадать!",
            reply_markup=remove_keyboard()
        )
        return WAITING_FOR_GUESS
    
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

async def handle_ai_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text
    
    await update.message.reply_text("🤔 Думаю...")
    
    mistral = MistralClient()
    response = await mistral.generate_response(question)
    
    await update.message.reply_text(
        f"💡 **Ответ**:\n\n{response}",
        parse_mode='Markdown',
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
                f"🎉 Правильно! Ты угадал число {secret_number} за {attempts} попыток!",
                reply_markup=get_main_keyboard()
            )
            return ConversationHandler.END
        elif guess < secret_number:
            await update.message.reply_text("📈 Загаданное число больше!")
        else:
            await update.message.reply_text("📉 Загаданное число меньше!")
            
    except ValueError:
        await update.message.reply_text("Пожалуйста, введите число!")

async def cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Диалог отменен.",
        reply_markup=get_main_keyboard()
    )
    return ConversationHandler.END
import logging
from telegram import Update
from telegram.ext import ContextTypes
from database.db_handler import DatabaseHandler
from keyboards.keyboards import get_main_keyboard

logger = logging.getLogger(__name__)

async def start_private(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    db = DatabaseHandler()
    db.add_user(user.id, user.username, user.first_name, user.last_name)
    
    welcome_text = f"""
    👋 Привет, {user.first_name}!

    Я многофункциональный бот с следующими возможностями:

    📰 **Новости** - получайте свежие новости по разным категориям
    🎮 **Игры** - участвуйте в активностях и играх
    💬 **AI Чат** - общайтесь с искусственным интеллектом
    📊 **Статистика** - просматривайте статистику активности

    Выберите действие на клавиатуре ниже 👇
    """
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=get_main_keyboard(),
        parse_mode='Markdown'
    )
    
    logger.info(f"User {user.id} started conversation")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
    📖 **Помощь по боту**

    **Основные команды:**
    /start - Начать работу с ботом
    /help - Получить справку

    **Функционал:**
    • Получение новостей по разным категориям
    • Мини-игры и активности
    • Общение с AI помощником

    Для начала работы нажмите /start
    """
    
    await update.message.reply_text(help_text, parse_mode='Markdown')
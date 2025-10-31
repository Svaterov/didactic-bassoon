import logging
from telegram import Update
from telegram.ext import ContextTypes
from services.mistral_client import MistralClient
from database.db_handler import DatabaseHandler

logger = logging.getLogger(__name__)

async def handle_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    
    message = update.message
    user = message.from_user
    text = message.text
    
    db = DatabaseHandler()
    
    mistral = MistralClient()
    has_profanity = await mistral.check_profanity(text)
    
    db.log_group_message(
        message_id=message.message_id,
        user_id=user.id,
        content=text,
        has_profanity=has_profanity
    )
    
    if has_profanity:
        try:
            await message.delete()
            warning_msg = await message.reply_text(
                f"⚠️ Сообщение от @{user.username or user.first_name} было удалено."
            )
        except Exception as e:
            logger.error(f"Error deleting message: {e}")

async def handle_new_chat_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for user in update.message.new_chat_members:
        welcome_text = f"""
        👋 Добро пожаловать, {user.first_name}!

        Правила группы:
        • Уважайте других участников
        • Не используйте нецензурную лексику
        • Спам запрещен
        """
        
        await update.message.reply_text(welcome_text)
        logger.info(f"New member joined: {user.id}")
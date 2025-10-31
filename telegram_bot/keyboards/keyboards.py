from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    keyboard = [
        ["📰 Последние новости", "🎮 Игры"],
        ["📊 Статистика", "🆘 Помощь"],
        ["💬 Поговорить с ИИ"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_news_keyboard():
    keyboard = [
        ["🔬 Технологии", "🏈 Спорт"],
        ["🎬 Развлечения", "🏥 Здоровье"],
        ["↩️ Назад"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_games_keyboard():
    keyboard = [
        ["🎯 Викторина", "🔢 Угадай число"],
        ["📝 Опрос", "↩️ Назад"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_channel_post_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("👍", callback_data="like_post"),
            InlineKeyboardButton("👎", callback_data="dislike_post")
        ],
        [
            InlineKeyboardButton("📝 Комментарий", callback_data="comment_post")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def remove_keyboard():
    return ReplyKeyboardRemove()
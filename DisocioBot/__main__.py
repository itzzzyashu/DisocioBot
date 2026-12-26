# https://github.com/python-telegram-bot/python-telegram-bot/wiki/Extensions---Your-first-Bot
# https://github.com/python-telegram-bot/python-telegram-bot/wiki/Architecture
# https://github.com/python-telegram-bot/python-telegram-bot/wiki/Builder-Pattern
#
from telegram import Update
from telegram.ext import ApplicationBuilder

from DisocioBot.learn import *
from DisocioBot.learn.bot_user_chat_data import error_handler
from DisocioBot.utils.envloader import *
from DisocioBot.utils.setup_handlers import register_handlers

if __name__ == "__main__":
    if telegram_bot_token:
        application = ApplicationBuilder().token(telegram_bot_token).build()
        register_handlers(application)
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        application.add_error_handler(error_handler)

from telegram import Update
from telegram.ext import ApplicationBuilder

from DisocioBot.learn import *
from DisocioBot.utils.envloader import *
from DisocioBot.utils.handlersdry import register_handlers

if __name__ == "__main__":
    if telegram_bot_token:
        application = ApplicationBuilder().token(telegram_bot_token).build()
        register_handlers(application)
        application.run_polling(allowed_updates=Update.ALL_TYPES)

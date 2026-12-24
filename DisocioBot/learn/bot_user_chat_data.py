import logging
from uuid import uuid4

from telegram import Update
from telegram.error import ChatMigrated
from telegram.ext import CommandHandler, ContextTypes, MessageHandler, filters

from DisocioBot.utils.setup_handlers import add_handler as on

logger = logging.getLogger(__name__)


@on(CommandHandler, "put")
async def put(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message or not update.effective_message.text:
        return
    key = str(uuid4())
    value = update.effective_message.text.partition(" ")[2]
    if not value:
        await update.effective_message.reply_text("Usage: /put <value>")
        return
    context.user_data[key] = value
    await update.effective_message.reply_text(key)


@on(CommandHandler, "get")
async def get(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message:
        return
    if not context.args:
        await update.effective_message.reply_text("Usage: /get <uuid>")
        return
    key = context.args[0]
    value = context.user_data.get(key, "Not found")
    await update.effective_message.reply_text(value)


@on(CommandHandler, "set_chat")
async def set_chat_value(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message or not update.effective_message.text:
        return
    value = update.effective_message.text.partition(" ")[2]
    if not value:
        await update.effective_message.reply_text("Usage: /set_chat <value>")
        return
    context.chat_data["note"] = value
    await update.effective_message.reply_text("Saved note in chat_data.")


@on(CommandHandler, "get_chat")
async def get_chat_value(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    value = context.chat_data.get("note", "Not found")
    await update.effective_message.reply_text(value)


@on(CommandHandler, "set_bot")
async def set_bot_value(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message or not update.effective_message.text:
        return
    value = update.effective_message.text.partition(" ")[2]
    if not value:
        await update.effective_message.reply_text("Usage: /set_bot <value>")
        return
    context.bot_data["global_note"] = value
    await update.effective_message.reply_text("Saved note in bot_data.")


@on(CommandHandler, "get_bot")
async def get_bot_value(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    value = context.bot_data.get("global_note", "Not found")
    await update.effective_message.reply_text(value)


@on(MessageHandler, filters.StatusUpdate.MIGRATE)
async def chat_migration(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    message = update.effective_message
    if not message:
        return
    application = context.application
    old_id = message.migrate_from_chat_id or message.chat_id
    new_id = message.migrate_to_chat_id or message.chat_id
    if old_id in application.chat_data:
        application.migrate_chat_data(old_chat_id=old_id, new_chat_id=new_id)


async def send_with_migration_handling(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    text: str,
) -> None:
    application = context.application
    try:
        await context.bot.send_message(chat_id=chat_id, text=text)
    except ChatMigrated as exc:
        new_id = exc.new_chat_id
        await context.bot.send_message(chat_id=new_id, text=text)
        message = update.effective_message
        old_id = (
            message.migrate_from_chat_id or chat_id if message else chat_id
        )
        if old_id in application.chat_data:
            application.migrate_chat_data(
                old_chat_id=old_id,
                new_chat_id=new_id,
            )


async def error_handler(
    update: object, context: ContextTypes.DEFAULT_TYPE
) -> None:
    logger.warning('Update "%s" caused error "%s"', update, context.error)
    if isinstance(context.error, ChatMigrated):
        logger.info("Chat migrated to new ID: %s", context.error.new_chat_id)

# https://github.com/python-telegram-bot/python-telegram-bot/wiki/Types-of-Handlers
# 
from uuid import uuid4

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.ext import (
    BusinessConnectionHandler,
    BusinessMessagesDeletedHandler,
    CallbackQueryHandler,
    ChatBoostHandler,
    ChatJoinRequestHandler,
    ChatMemberHandler,
    ChosenInlineResultHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    InlineQueryHandler,
    MessageHandler,
    MessageReactionHandler,
    PollAnswerHandler,
    PollHandler,
    PreCheckoutQueryHandler,
    ShippingQueryHandler,
    filters,
)

from DisocioBot.utils.setup_handlers import add_handler as on


@on(BusinessConnectionHandler)
async def business_connection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.business_connection:
        await context.bot.send_message(update.business_connection.user.id, "Connected")


@on(BusinessMessagesDeletedHandler)
async def business_messages_deleted(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.deleted_business_messages:
        return
    if update.deleted_business_messages:
        await context.bot.send_message(
            update.deleted_business_messages.chat.id, "Deleted"
        )


@on(ChatMemberHandler, ChatMemberHandler.ANY_CHAT_MEMBER)
async def chat_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    member = update.chat_member or update.my_chat_member
    if member:
        await context.bot.send_message(member.chat.id, member.new_chat_member.status)


@on(ChatJoinRequestHandler)
async def chat_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.chat_join_request:
        await update.chat_join_request.approve()


@on(ChatBoostHandler)
async def chat_boost(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.chat_boost:
        await context.bot.send_message(update.chat_boost.chat.id, "Boosted")


@on(ChosenInlineResultHandler)
async def chosen_inline_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.chosen_inline_result:
        await context.bot.send_message(
            update.chosen_inline_result.from_user.id,
            update.chosen_inline_result.result_id,
        )


@on(ShippingQueryHandler)
async def shipping_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.shipping_query:
        await update.shipping_query.answer(ok=True, shipping_options=[])


@on(PreCheckoutQueryHandler)
async def pre_checkout_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.pre_checkout_query:
        await update.pre_checkout_query.answer(ok=True)


@on(PollHandler)
async def poll_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.poll:
        await context.bot.send_message(
            update.effective_chat.id if update.effective_chat else 0,
            update.poll.question,
        )


@on(PollAnswerHandler)
async def poll_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.poll_answer or not update.poll_answer.user or not update.poll_answer.user.id:
        return
    await context.bot.send_message(
        update.poll_answer.user.id, str(update.poll_answer.option_ids)
    )


@on(MessageReactionHandler)
async def message_reaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message_reaction:
        await context.bot.send_message(update.message_reaction.chat.id, "Reacted")


async def conv_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text("Send text")
    return 1


async def conv_step(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text("Done")
    return ConversationHandler.END


async def conv_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text("Cancelled")
    return ConversationHandler.END


@on(
    ConversationHandler,
    [CommandHandler("quiz", conv_start)],
    {1: [MessageHandler(filters.TEXT & ~filters.COMMAND, conv_step)]},
    [CommandHandler("cancel", conv_cancel)],
)
async def conv_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pass



@on(CommandHandler, "start")
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        if not update.effective_chat:
            return

        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="I am a telegram bot, please talk to me!",
        )
        return
    if not update.message:
        return
    user_says = " ".join(context.args[0].split("_"))
    await update.message.reply_text(
        "You said: " + user_says, reply_to_message_id=update.message.message_id
    )


@on(MessageHandler, filters.TEXT & (~filters.COMMAND))
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.message or not update.message.text:
        return
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=update.message.text,
    )


@on(CommandHandler, "caps")
async def caps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args or not update.effective_chat:
        return
    text_caps = " ".join(context.args).upper()
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=text_caps,
    )


@on(InlineQueryHandler)
async def inline_caps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.inline_query:
        return
    query = update.inline_query.query.strip()
    if not query:
        return
    results = []
    results.append(
        InlineQueryResultArticle(
            id=str(uuid4()),
            title="Caps",
            input_message_content=InputTextMessageContent(query.upper()),
        )
    )
    await context.bot.answer_inline_query(update.inline_query.id, results)


@on(CommandHandler, "sendinlinebutton")
async def send_inline_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sends a message with an inline buttons attached."""
    keyboard = [[InlineKeyboardButton("Button To Vanish", callback_data="test_inline_keyboard_button")]]
    if not update.message:
        return
    await update.message.reply_text(
        "Spam it", reply_markup=InlineKeyboardMarkup(keyboard)
    )


@on(CallbackQueryHandler, pattern=r"^test_inline_keyboard_button$")
async def inline_button__get_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    """Parses the CallbackQuery and updates the message text."""
    query = update.callback_query
    if not query:
        return
    await query.answer()
    await query.edit_message_text(text="You did it")


@on(MessageHandler, filters.COMMAND)
async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat:
        return
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Sorry, this is an invalid command!",
    )

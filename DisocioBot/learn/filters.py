from telegram import Message, MessageEntity, Update
from telegram.ext import ContextTypes, MessageHandler, filters
from telegram.ext.filters import MessageFilter, UpdateFilter

from DisocioBot.utils.setup_handlers import add_handler as on


class FilterAwesome(MessageFilter):
    def filter(self, message: Message) -> bool:
        return bool(
            message.text and "python-telegram-bot is awesome" in message.text.lower()
        )


class FilterChannelPost(UpdateFilter):
    def filter(self, update: Update) -> bool:
        return update.channel_post is not None


class FilterKeywordData(MessageFilter):
    def __init__(self, keywords: list[str]) -> None:
        super().__init__(name="FilterKeywordData", data_filter=True)
        self.keywords = [kw.lower() for kw in keywords]

    def filter(self, message: Message) -> dict[str, list[str]] | bool:
        if not message.text:
            return False
        text_lower = message.text.lower()
        found = [kw for kw in self.keywords if kw in text_lower]
        if found:
            return {"matched_keywords": found}
        return False


filter_awesome = FilterAwesome()
filter_channel_post = FilterChannelPost()
filter_keyword_data = FilterKeywordData(keywords=["python", "telegram", "bot"])


@on(MessageHandler, filters.VIDEO | filters.PHOTO | filters.Document.ALL)
async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text("Received a video, photo, or document.")


@on(MessageHandler, filters.FORWARDED & filters.PHOTO)
async def handle_forwarded_photo(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text("Received a forwarded photo.")


@on(
    MessageHandler,
    filters.TEXT
    & (filters.Entity(MessageEntity.URL) | filters.Entity(MessageEntity.TEXT_LINK)),
)
async def handle_text_with_link(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text("This text message contains a link.")


@on(MessageHandler, filters.PHOTO & (~filters.FORWARDED))
async def handle_original_photo(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text("Received a non-forwarded photo.")


@on(MessageHandler, filters.PHOTO ^ filters.CAPTION)
async def handle_photo_xor_caption(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text(
        "Message has either a photo without a caption, or a caption without a photo."
    )


@on(MessageHandler, filter_awesome)
async def handle_awesome(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text("Yes, python-telegram-bot is awesome!")


@on(MessageHandler, filter_channel_post)
async def handle_channel_post(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.channel_post:
        return
    await update.channel_post.reply_text("Detected a channel post update.")


@on(MessageHandler, filter_keyword_data)
async def handle_keyword_data(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message:
        return
    matched = getattr(context, "matched_keywords", [])
    await update.effective_message.reply_text(
        f"Matched keywords: {', '.join(matched)}"
    )

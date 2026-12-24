import asyncio
from html import escape
from io import BytesIO
from pathlib import Path

from telegram import (
    InputFile,
    InputMediaDocument,
    InputMediaPhoto,
    PhotoSize,
    Update,
)
from telegram.constants import ChatAction, ParseMode
from telegram.error import TelegramError
from telegram.ext import CommandHandler, ContextTypes

from DisocioBot.utils.setup_handlers import add_handler as on

FALLBACK_DOCUMENT_URL = "https://python-telegram-bot.org/static/testfiles/telegram.gif"
FALLBACK_PHOTO_URL = "https://python-telegram-bot.org/static/assets/ptb-logo_240.png"
FALLBACK_AUDIO_URL = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
FALLBACK_VIDEO_URL = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"
FALLBACK_ANIMATION_URL = "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjEx/giphy.gif"


@on(CommandHandler, "ssf")
async def send_selected_file(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    if not context.args:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Usage: /ssf <local_path | file_id>",
        )
        return

    file_location = context.args[0]

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.UPLOAD_DOCUMENT
    )

    local_path = Path(file_location)
    if local_path.is_file():
        with local_path.open("rb") as f:
            await context.bot.send_document(
                chat_id=update.effective_chat.id,
                document=InputFile(f, filename=local_path.name),
                caption="Here is your local file.",
            )
        return

    try:
        await context.bot.send_document(
            chat_id=update.effective_chat.id,
            document=file_location,
            caption="Got this from the file_id you provided.",
        )
        return
    except TelegramError:
        pass

    sent_msg = await context.bot.send_document(
        chat_id=update.effective_chat.id,
        document=FALLBACK_DOCUMENT_URL,
        caption=(
            f"No file found for: {file_location}\n"
            "Sent fallback file from URL instead."
        ),
    )

    media_obj = sent_msg.document or sent_msg.animation
    if media_obj:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"<b>This File's ID:</b> <code>{escape(media_obj.file_id)}</code>",
            parse_mode=ParseMode.HTML,
        )


@on(CommandHandler, "send_mem")
async def send_in_memory_file(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    buffer = BytesIO(b"Hello from DisocioBot!\nGenerated purely in RAM.")
    buffer.name = "dynamic_report.txt"

    await context.bot.send_document(
        chat_id=update.effective_chat.id,
        document=InputFile(buffer),
        caption="Sent directly from memory using BytesIO and InputFile!",
    )


@on(CommandHandler, "photo")
async def send_photo_example(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.UPLOAD_PHOTO
    )

    use_spoiler = bool(context.args and context.args[0].lower() == "spoiler")

    msg = await context.bot.send_photo(
        chat_id=update.effective_chat.id,
        photo=FALLBACK_PHOTO_URL,
        caption="Sent via send_photo (tap to reveal if spoiler is on).",
        has_spoiler=use_spoiler,
    )

    largest_photo = msg.photo[-1]
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=(
            f"<b>Largest Photo Resolution:</b> {largest_photo.width}x{largest_photo.height}\n"
            f"<b>Photo file_id:</b> <code>{escape(largest_photo.file_id)}</code>"
        ),
        parse_mode=ParseMode.HTML,
    )


@on(CommandHandler, "audio")
async def send_audio_example(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.UPLOAD_VOICE
    )

    await context.bot.send_audio(
        chat_id=update.effective_chat.id,
        audio=FALLBACK_AUDIO_URL,
        title="Telegram Test Audio",
        performer="PTB Examples",
        caption="Sent with send_audio() (shows title & artist).",
    )

    await context.bot.send_voice(
        chat_id=update.effective_chat.id,
        voice=FALLBACK_AUDIO_URL,
        caption="Sent with send_voice() (shows waveform bubble).",
    )


@on(CommandHandler, "video")
async def send_video_example(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.UPLOAD_VIDEO
    )

    await context.bot.send_video(
        chat_id=update.effective_chat.id,
        video=FALLBACK_VIDEO_URL,
        supports_streaming=True,
        caption="Standard video via send_video().",
    )

    await context.bot.send_animation(
        chat_id=update.effective_chat.id,
        animation=FALLBACK_ANIMATION_URL,
        caption="Looping animation via send_animation().",
    )


@on(CommandHandler, "sticker")
async def send_sticker_example(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.CHOOSE_STICKER
    )

    if not context.args:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Usage: /sticker <file_id_or_sticker_url>",
        )
        return

    sent_msg = await context.bot.send_sticker(
        chat_id=update.effective_chat.id,
        sticker=context.args[0],
    )

    if sent_msg.sticker:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                f"<b>Sticker Emoji:</b> {escape(sent_msg.sticker.emoji or 'None')}\n"
                f"<b>Sticker file_id:</b> <code>{escape(sent_msg.sticker.file_id)}</code>"
            ),
            parse_mode=ParseMode.HTML,
        )


@on(CommandHandler, "smg")
async def send_media_group(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return

    gitignore_path = Path(".gitignore")
    if gitignore_path.is_file():
        gitignore_bytes = BytesIO(gitignore_path.read_bytes())
        gitignore_bytes.name = ".gitignore"
        doc_1 = InputMediaDocument(
            media=InputFile(gitignore_bytes),
            caption="First document in album",
        )
        doc_2 = InputMediaDocument(
            media=FALLBACK_DOCUMENT_URL,
            caption="Second document in album",
        )
        await context.bot.send_media_group(
            chat_id=update.effective_chat.id,
            media=[doc_1, doc_2],
        )

    photo_album = [
        InputMediaPhoto(
            media=FALLBACK_PHOTO_URL,
            caption="Photo album caption (shown under the whole grid)",
        ),
        InputMediaPhoto(
            media=FALLBACK_PHOTO_URL,
        ),
    ]
    await context.bot.send_media_group(
        chat_id=update.effective_chat.id,
        media=photo_album,
    )


@on(CommandHandler, "ef")
async def edit_file(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat:
        return

    sent_message = await context.bot.send_document(
        chat_id=update.effective_chat.id,
        document=FALLBACK_DOCUMENT_URL,
        caption="Original file... (will be replaced in 2 seconds)",
    )

    await asyncio.sleep(2)

    gitignore_path = Path(".gitignore")
    if not gitignore_path.is_file():
        return

    gitignore_bytes = BytesIO(gitignore_path.read_bytes())
    gitignore_bytes.name = ".gitignore"
    await context.bot.edit_message_media(
        chat_id=update.effective_chat.id,
        message_id=sent_message.message_id,
        media=InputMediaDocument(
            media=InputFile(gitignore_bytes),
            caption="Edited file!",
        ),
    )


@on(CommandHandler, "info")
async def inspect_media_info(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat or not update.effective_message:
        return

    target = update.effective_message.reply_to_message
    if not target or not target.effective_attachment:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Reply to any photo, video, audio, voice, sticker, or document with /info.",
        )
        return

    attachment = target.effective_attachment
    media_type = type(attachment).__name__

    if isinstance(attachment, tuple):
        attachment = attachment[-1]
        media_type = "Photo (Largest Size)"

    file_size = getattr(attachment, "file_size", 0) or 0
    size_kb = round(file_size / 1024, 2)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=(
            f"<b>Type:</b> {escape(media_type)}\n"
            f"<b>Size:</b> {size_kb} KB\n"
            f"<b>file_unique_id:</b> <code>{escape(attachment.file_unique_id)}</code>\n"
            f"<b>file_id:</b> <code>{escape(attachment.file_id)}</code>"
        ),
        parse_mode=ParseMode.HTML,
    )


@on(CommandHandler, "dl")
async def download_file(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat or not update.effective_message:
        return

    target_msg = update.effective_message.reply_to_message
    if not target_msg or not target_msg.effective_attachment:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Reply to a message containing a file, photo, video, sticker, or audio with /dl.",
        )
        return

    attachment = target_msg.effective_attachment

    if isinstance(attachment, tuple):
        largest_photo: PhotoSize = attachment[-1]
        tg_file = await largest_photo.get_file()
        default_name = f"photo_{largest_photo.file_unique_id}.jpg"
    else:
        tg_file = await attachment.get_file()
        orig_name = getattr(attachment, "file_name", None)
        if orig_name:
            default_name = Path(orig_name).name
        elif target_msg.sticker:
            ext = (
                "tgs"
                if target_msg.sticker.is_animated
                else "webm"
                if target_msg.sticker.is_video
                else "webp"
            )
            default_name = f"sticker_{attachment.file_unique_id}.{ext}"
        elif target_msg.voice:
            default_name = f"voice_{attachment.file_unique_id}.ogg"
        elif target_msg.video_note:
            default_name = f"videonote_{attachment.file_unique_id}.mp4"
        else:
            default_name = f"file_{attachment.file_unique_id}"

    download_dir = Path("downloads")
    download_dir.mkdir(exist_ok=True)
    filename = Path(context.args[0]).name if context.args else default_name
    save_path = download_dir / filename
    saved_path = await tg_file.download_to_drive(custom_path=save_path)
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=f"Saved locally to: <code>{escape(str(saved_path))}</code>",
        parse_mode=ParseMode.HTML,
    )
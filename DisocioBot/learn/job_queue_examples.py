from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from DisocioBot.utils.setup_handlers import add_handler as on


async def callback_minute(context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.job or context.job.chat_id is None:
        return
    await context.bot.send_message(
        chat_id=context.job.chat_id, text="One message every minute"
    )


async def callback_30(context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.job or context.job.chat_id is None:
        return
    await context.bot.send_message(
        chat_id=context.job.chat_id, text="A single message with 30s delay"
    )


async def callback_alarm(context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.job or context.job.chat_id is None:
        return
    await context.bot.send_message(
        chat_id=context.job.chat_id, text=f"BEEP {context.job.data}!"
    )


@on(CommandHandler, "repeat_minute")
async def start_repeating_job(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat or not context.job_queue:
        return
    chat_id = update.effective_chat.id
    job = context.job_queue.run_repeating(
        callback_minute,
        interval=60,
        first=10,
        chat_id=chat_id,
        name=f"minute_{chat_id}",
    )
    context.chat_data["minute_job"] = job
    await update.effective_chat.send_message(
        "Started repeating job (every 60s, first in 10s)."
    )


@on(CommandHandler, "toggle_minute")
async def toggle_repeating_job(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return
    job = context.chat_data.get("minute_job")
    if not job:
        await update.effective_chat.send_message("No active minute job found.")
        return
    job.enabled = not job.enabled
    state = "enabled" if job.enabled else "disabled"
    await update.effective_chat.send_message(f"Minute job {state}.")


@on(CommandHandler, "stop_minute")
async def stop_repeating_job(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat:
        return
    job = context.chat_data.pop("minute_job", None)
    if not job:
        await update.effective_chat.send_message("No active minute job found.")
        return
    job.schedule_removal()
    await update.effective_chat.send_message(
        "Minute job scheduled for removal."
    )


@on(CommandHandler, "delay30")
async def schedule_once_30(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat or not context.job_queue:
        return
    chat_id = update.effective_chat.id
    context.job_queue.run_once(callback_30, 30, chat_id=chat_id)
    await update.effective_chat.send_message(
        "Scheduled a single message in 30 seconds."
    )


@on(CommandHandler, "timer")
async def callback_timer(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat or not context.job_queue:
        return
    chat_id = update.effective_chat.id
    name = update.effective_chat.full_name or str(chat_id)
    await context.bot.send_message(
        chat_id=chat_id, text="Setting a timer for 1 minute!"
    )
    context.job_queue.run_once(
        callback_alarm, 60, data=name, chat_id=chat_id
    )

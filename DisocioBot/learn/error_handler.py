import logging

from telegram.error import BadRequest, NetworkError, RetryAfter, TelegramError
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    err = context.error

    if isinstance(err, RetryAfter):
        logger.warning(
            "Flood limit hit! Telegram asked to wait %s seconds. Update: %s",
            err.retry_after,
            update,
        )
    elif isinstance(err, BadRequest):
        logger.error("BadRequest: %s | Update: %s", err.message, update)
    elif isinstance(err, NetworkError):
        logger.warning("Network issue communicating with Telegram: %s", err)
    elif isinstance(err, TelegramError):
        logger.error("Telegram API error: %s", err, exc_info=err)
    elif err is not None:
        logger.exception("Unexpected error while handling update:", exc_info=err)

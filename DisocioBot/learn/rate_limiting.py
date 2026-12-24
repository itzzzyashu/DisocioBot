import asyncio
import logging
from collections.abc import Callable, Coroutine
from typing import Any

from telegram import Update
from telegram.error import RetryAfter
from telegram.ext import AIORateLimiter, BaseRateLimiter, CommandHandler, ContextTypes

from DisocioBot.utils.setup_handlers import add_handler as on

logger = logging.getLogger(__name__)


class PriorityRateLimiter(BaseRateLimiter[Any]):
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 0.05,
        group_delay: float = 3.0,
    ) -> None:
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.group_delay = group_delay
        self._high_priority_lock = asyncio.Lock()
        self._low_priority_lock = asyncio.Lock()

    async def initialize(self) -> None:
        pass

    async def shutdown(self) -> None:
        pass

    async def process_request(
        self,
        callback: Callable[..., Coroutine[Any, Any, Any]],
        args: list[Any],
        kwargs: dict[str, Any],
        endpoint: str,
        data: dict[str, Any],
        rate_limit_args: Any,
    ) -> Any:
        priority = 0
        if isinstance(rate_limit_args, dict):
            priority = rate_limit_args.get("priority", 0)

        chat_id = kwargs.get("chat_id")
        is_group = isinstance(chat_id, int) and chat_id < 0
        lock = (
            self._low_priority_lock if priority < 0 else self._high_priority_lock
        )

        for attempt in range(self.max_retries + 1):
            async with lock:
                if priority < 0:
                    await asyncio.sleep(self.base_delay * 2)
                else:
                    await asyncio.sleep(self.base_delay)
                if is_group:
                    await asyncio.sleep(self.group_delay)
                try:
                    return await callback(*args, **kwargs)
                except RetryAfter as exc:
                    if attempt == self.max_retries:
                        raise
                    await asyncio.sleep(float(exc.retry_after) + 0.1)


def build_default_rate_limiter() -> AIORateLimiter:
    return AIORateLimiter(max_retries=5)


def build_custom_rate_limiter() -> PriorityRateLimiter:
    return PriorityRateLimiter(max_retries=3)


@on(CommandHandler, "start")
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text("Hello World!")


async def _send_broadcast_item(
    context: ContextTypes.DEFAULT_TYPE,
    user_id: int,
    text: str,
    allow_paid_broadcast: bool,
) -> None:
    kwargs: dict[str, Any] = {
        "chat_id": user_id,
        "text": text,
        "rate_limit_args": {"priority": -1},
    }
    if allow_paid_broadcast:
        kwargs["allow_paid_broadcast"] = True
    await context.bot.send_message(**kwargs)


@on(CommandHandler, "broadcast")
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat:
        return

    user_ids: list[int] = context.bot_data.get("broadcast_user_ids", [1, 2, 3])
    allow_paid_broadcast = bool(
        context.args and context.args[0].lower() == "paid"
    )
    text = "Hello World!"

    await update.effective_chat.send_message("Starting the broadcast...")
    context.application.create_task(
        asyncio.gather(
            *(
                _send_broadcast_item(
                    context,
                    user_id,
                    text,
                    allow_paid_broadcast=allow_paid_broadcast,
                )
                for user_id in user_ids
            )
        ),
        update=update,
    )

import asyncio
from dataclasses import dataclass

from telegram import Update
from telegram.ext import BaseUpdateProcessor, CommandHandler, ContextTypes, MessageHandler, filters

from DisocioBot.utils.setup_handlers import add_handler as on

BEGINNING_TRANSACTION = "BEGINNING_TRANSACTION"
CALCULATED_TRANSACTION = "CALCULATED_TRANSACTION"
FINISHED_TRANSACTION = "FINISHED_TRANSACTION"


@dataclass
class Account:
    account_id: int
    balance: float


class MockBank:
    def __init__(self) -> None:
        self.accounts: dict[int, float] = {}
        self.logs: list[tuple[str, float, int, int]] = []

    def read_account(self, account_id: int) -> Account:
        return Account(account_id=account_id, balance=self.accounts.get(account_id, 100.0))

    def write_account(self, account: Account) -> None:
        self.accounts[account.account_id] = account.balance

    def log(self, action: str, amount: float, source_id: int, target_id: int) -> None:
        self.logs.append((action, amount, source_id, target_id))


bank = MockBank()


class ThrottledUpdateProcessor(BaseUpdateProcessor):
    def __init__(self, max_concurrent_updates: int = 10) -> None:
        super().__init__(max_concurrent_updates=max_concurrent_updates)

    async def do_process_update(self, update: object, coroutine: object) -> None:
        if isinstance(update, Update) and update.callback_query:
            await asyncio.sleep(5)
        await coroutine

    async def initialize(self) -> None:
        pass

    async def shutdown(self) -> None:
        pass


@on(MessageHandler, filters.TEXT & ~filters.COMMAND, block=False)
async def echo_non_blocking(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_message or not update.effective_message.text:
        return
    await asyncio.sleep(1)
    await update.effective_message.reply_text(update.effective_message.text)


async def log_and_notify(
    bot,
    action: str,
    amount: float,
    source_id: int,
    target_id: int,
    chat_id: int,
    message: str,
) -> None:
    bank.log(action, amount, source_id, target_id)
    await bot.send_message(chat_id=chat_id, text=message)


@on(CommandHandler, "transaction", block=True)
async def safe_transaction(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.effective_chat or not update.effective_user:
        return

    if not context.args or len(context.args) < 2:
        await update.effective_chat.send_message(
            "Usage: /transaction <amount> <recipient_id>"
        )
        return

    try:
        amount = float(context.args[0])
        target_id = int(context.args[1])
    except ValueError:
        await update.effective_chat.send_message(
            "Amount must be a number and recipient_id must be an integer."
        )
        return

    chat_id = update.effective_chat.id
    source_id = update.effective_user.id

    context.application.create_task(
        log_and_notify(
            context.bot,
            BEGINNING_TRANSACTION,
            amount,
            source_id,
            target_id,
            chat_id,
            "Preparing...",
        ),
        update=update,
    )

    source = bank.read_account(source_id)
    target = bank.read_account(target_id)

    source.balance -= amount
    target.balance += amount

    context.application.create_task(
        log_and_notify(
            context.bot,
            CALCULATED_TRANSACTION,
            amount,
            source_id,
            target_id,
            chat_id,
            "Transferring money...",
        ),
        update=update,
    )

    bank.write_account(source)
    bank.write_account(target)

    context.application.create_task(
        log_and_notify(
            context.bot,
            FINISHED_TRANSACTION,
            amount,
            source_id,
            target_id,
            chat_id,
            "Done!",
        ),
        update=update,
    )

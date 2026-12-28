import asyncio
import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from DisocioBot.utils.setup_handlers import add_handler as on

WIN_MATCHES = (
    (1, 2, 3),
    (4, 5, 6),
    (7, 8, 9),
    (1, 4, 7),
    (2, 5, 8),
    (3, 6, 9),
    (1, 5, 9),
    (3, 5, 7),
)


def _fresh_board() -> list[dict]:
    return [{"user": None, "index": i, "sign": "♦️"} for i in range(1, 10)]


def create_tictactoe_keyboard(
    user_clicks: list[dict] | None = None,
    *,
    game_over: bool = False,
) -> InlineKeyboardMarkup:
    board = user_clicks if user_clicks is not None else _fresh_board()
    rows: list[list[InlineKeyboardButton]] = []

    for row_idx in range(3):
        row: list[InlineKeyboardButton] = []
        for col_idx in range(3):
            cell = board[row_idx * 3 + col_idx]
            row.append(
                InlineKeyboardButton(
                    text=cell["sign"],
                    callback_data=f"btn_{cell['index']}",
                )
            )
        rows.append(row)

    reset_label = "Play Again" if game_over else "Reset the Game"
    rows.append([InlineKeyboardButton(reset_label, callback_data="reset_game")])
    return InlineKeyboardMarkup(rows)


def _has_won(board: list[dict], player: str) -> bool:
    choices = {cell["index"] for cell in board if cell["user"] == player}
    if len(choices) < 3:
        return False
    return any(all(pos in choices for pos in line) for line in WIN_MATCHES)


@on(CommandHandler, "tictactoe")
async def tictactoe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or context.user_data is None:
        return

    board = _fresh_board()
    context.user_data["user_clicks"] = board
    context.user_data["user_chance"] = True
    context.user_data["user_chance_count"] = 0
    context.user_data["bot_chance_count"] = 0
    context.user_data["game_over"] = False

    await update.message.reply_text(
        text="Your turn (❌). Pick a square!",
        reply_markup=create_tictactoe_keyboard(board),
    )


@on(CallbackQueryHandler, pattern=r"^(btn_[1-9]|reset_game)$")
async def handle_click(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query or not update.effective_user or context.user_data is None:
        return

    data = query.data or ""

    if data == "reset_game":
        await query.answer()
        board = _fresh_board()
        context.user_data["user_clicks"] = board
        context.user_data["user_chance"] = True
        context.user_data["user_chance_count"] = 0
        context.user_data["bot_chance_count"] = 0
        context.user_data["game_over"] = False
        await query.edit_message_text(
            text="Game reset! Your turn (❌).",
            reply_markup=create_tictactoe_keyboard(board),
        )
        return

    user_clicks: list[dict] | None = context.user_data.get("user_clicks")
    if user_clicks is None:
        await query.answer("Start a game first with /tictactoe.", show_alert=True)
        return

    if context.user_data.get("game_over"):
        await query.answer("Game is already over. Tap Play Again!", show_alert=True)
        return

    if not context.user_data.get("user_chance", False):
        await query.answer(
            "This is not your chance, wait for yours!", show_alert=True
        )
        return

    btn_index_clicked = int(data.split("_")[1])
    clicked_cell = user_clicks[btn_index_clicked - 1]
    if clicked_cell["user"] is not None:
        await query.answer(
            f"This option has already been chosen by {clicked_cell['user']}\nPlease choose another!",
            show_alert=True,
        )
        return

    await query.answer()

    # User move
    clicked_cell["user"] = "User"
    clicked_cell["sign"] = "❌"
    context.user_data["user_chance_count"] += 1

    if _has_won(user_clicks, "User"):
        context.user_data["game_over"] = True
        context.user_data["user_chance"] = False
        await query.edit_message_text(
            text="Congratulations! You won the game\nWould you like to play again?",
            reply_markup=create_tictactoe_keyboard(user_clicks, game_over=True),
        )
        return

    available_choices = [c["index"] for c in user_clicks if c["user"] is None]
    if not available_choices:
        context.user_data["game_over"] = True
        context.user_data["user_chance"] = False
        await query.edit_message_text(
            text="Game Draw\nWould you like to play again?",
            reply_markup=create_tictactoe_keyboard(user_clicks, game_over=True),
        )
        return

    # Bot move
    context.user_data["user_chance"] = False
    await query.edit_message_text(
        text=f"You chose button index: {btn_index_clicked}\nPlease wait for me to respond!",
        reply_markup=create_tictactoe_keyboard(user_clicks),
    )

    await asyncio.sleep(2)

    available_choices = [c["index"] for c in user_clicks if c["user"] is None]
    if not available_choices:
        context.user_data["game_over"] = True
        await query.edit_message_text(
            text="Game Draw\nWould you like to play again?",
            reply_markup=create_tictactoe_keyboard(user_clicks, game_over=True),
        )
        return

    bot_chosen_index = random.choice(available_choices)
    bot_cell = user_clicks[bot_chosen_index - 1]
    bot_cell["user"] = "Bot"
    bot_cell["sign"] = "⭕️"
    context.user_data["bot_chance_count"] += 1

    if _has_won(user_clicks, "Bot"):
        context.user_data["game_over"] = True
        await query.edit_message_text(
            text=f"I have chosen button index {bot_chosen_index}\nThe bot has won the game.\nWould you like to play again?",
            reply_markup=create_tictactoe_keyboard(user_clicks, game_over=True),
        )
        return

    if all(c["user"] is not None for c in user_clicks):
        context.user_data["game_over"] = True
        await query.edit_message_text(
            text=f"I have chosen button index {bot_chosen_index}\nGame Draw\nWould you like to play again?",
            reply_markup=create_tictactoe_keyboard(user_clicks, game_over=True),
        )
        return

    context.user_data["user_chance"] = True
    await query.edit_message_text(
        text=f"I have chosen button index {bot_chosen_index}",
        reply_markup=create_tictactoe_keyboard(user_clicks),
    )
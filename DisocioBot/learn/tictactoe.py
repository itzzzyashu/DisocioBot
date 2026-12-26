from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from DisocioBot.utils.setup_handlers import add_handler as on

EMPTY = "⬜"
PLAYER_X = "❌"
PLAYER_O = "⭕"
GAMES_KEY = "ttt_games"

WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
)


def check_winner(board: list[str]) -> str | None:
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


def build_inline_keyboard(
    board: list[str], game_over: bool = False
) -> InlineKeyboardMarkup:
    keyboard = []
    for row in range(3):
        row_buttons = []
        for col in range(3):
            index = row * 3 + col
            row_buttons.append(
                InlineKeyboardButton(
                    text=board[index],
                    callback_data=f"ttt:{index}",
                )
            )
        keyboard.append(row_buttons)

    if game_over:
        keyboard.append(
            [InlineKeyboardButton(text="Play Again", callback_data="ttt:reset")]
        )

    return InlineKeyboardMarkup(keyboard)


@on(CommandHandler, "tictactoe")
async def tictactoe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or context.chat_data is None:
        return

    board = [EMPTY] * 9
    msg = await update.message.reply_text(
        text=f"Tic-Tac-Toe: {PLAYER_X}'s turn!",
        reply_markup=build_inline_keyboard(board),
    )

    games: dict[int, dict] = context.chat_data.setdefault(GAMES_KEY, {})
    games[msg.message_id] = {"board": board, "over": False}


@on(CallbackQueryHandler, pattern=r"^ttt:([0-8]|reset)$")
async def handle_click(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    query = update.callback_query
    if not query or not query.data or not query.message or context.chat_data is None:
        return

    games: dict[int, dict] = context.chat_data.setdefault(GAMES_KEY, {})
    message_id = query.message.message_id
    action = query.data.split(":")[1]

    # Reset button
    if action == "reset":
        await query.answer("New game started!")
        board = [EMPTY] * 9
        games[message_id] = {"board": board, "over": False}
        await query.edit_message_text(
            text=f"Tic-Tac-Toe: {PLAYER_X}'s turn!",
            reply_markup=build_inline_keyboard(board),
        )
        return

    game = games.get(message_id)
    if game is None:
        await query.answer("This game expired. Send /tictactoe for a new one.", show_alert=True)
        return

    if game["over"]:
        await query.answer("Game over! Tap 'Play Again' to restart.")
        return

    board: list[str] = game["board"]
    index = int(action)

    # Ignore already-occupied squares
    if board[index] != EMPTY:
        await query.answer("That square is already taken.")
        return

    await query.answer()

    # Determine current turn from move count
    current_player = PLAYER_X if board.count(PLAYER_X) <= board.count(PLAYER_O) else PLAYER_O
    board[index] = current_player

    winner = check_winner(board)
    if winner:
        game["over"] = True
        text = f"🎉 {winner} wins!"
    elif EMPTY not in board:
        game["over"] = True
        text = "🤝 It's a draw!"
    else:
        next_player = PLAYER_O if current_player == PLAYER_X else PLAYER_X
        text = f"Tic-Tac-Toe: {next_player}'s turn!"

    await query.edit_message_text(
        text=text,
        reply_markup=build_inline_keyboard(board, game_over=game["over"]),
    )
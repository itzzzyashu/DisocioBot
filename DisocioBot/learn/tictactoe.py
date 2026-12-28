import asyncio
import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from DisocioBot.utils.setup_handlers import add_handler as on


def create_tictactoe_keyboard(user_clicks=None) -> InlineKeyboardMarkup:
    inline_keyboard_buttons = []
    button_index = 0
    if user_clicks is not None:
        for i in range(3):
            button_row = []
            for j in range(3):
                button_index += 1
                sign = user_clicks[button_index - 1]["sign"]
                button_row.append(
                    InlineKeyboardButton(text=sign, callback_data=f"btn_{button_index}")
                )
            inline_keyboard_buttons.append(button_row)
    else:
        for i in range(3):
            button_row = []
            for j in range(3):
                button_index += 1
                button_row.append(
                    InlineKeyboardButton(text="♦️", callback_data=f"btn_{button_index}")
                )
            inline_keyboard_buttons.append(button_row)

    inline_keyboard_buttons_ready = [
        button_row for button_row in inline_keyboard_buttons
    ]
    inline_keyboard_buttons_ready.append(
        [InlineKeyboardButton("Reset the Game", callback_data="reset_game")]
    )
    return InlineKeyboardMarkup(inline_keyboard_buttons_ready)


def is_win_impossible(user_clicks: list) -> bool:
    win_matches = [
        [1, 2, 3], [1, 4, 7], [4, 5, 6], [2, 5, 8],
        [3, 6, 9], [7, 8, 9], [1, 5, 9], [3, 5, 7],
    ]
    owners = {item["index"]: item["user"] for item in user_clicks}
    user_can_win = any(all(owners[idx] != "Bot" for idx in line) for line in win_matches)
    bot_can_win = any(all(owners[idx] != "User" for idx in line) for line in win_matches)
    return not user_can_win and not bot_can_win
    

@on(CommandHandler, "tictactoe")
async def tictactoe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or context.user_data is None:
        return
    context.user_data["user_clicks"] = [
        {"user": None, "index": i, "sign": "♦️"} for i in range(1, 10)
    ]
    context.user_data["user_chance"] = True
    context.user_data["user_chance_count"] = 0
    context.user_data["bot_chance_count"] = 0
    context.user_data["game_over"] = False
    await update.message.reply_text(
        text="Click to check which index have you clicked!",
        reply_markup=create_tictactoe_keyboard(),
    )


@on(CallbackQueryHandler, pattern=r"^(btn_[1-9]|reset_game)$")
async def handle_click(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if (
        not update
        or not update.effective_user
        or not update.callback_query
        or not context.user_data
    ):
        return

    if str(update.callback_query.data).startswith("btn_"):
        if context.user_data.get("game_over"):
            await update.callback_query.answer(
                text="Game is over! Click Reset the Game to play again.",
                show_alert=True,
            )
            return

        user_chance: bool = context.user_data["user_chance"]

        if user_chance == True:
            user_clicks: list = context.user_data["user_clicks"]
            btn_index_clicked = int(str(update.callback_query.data).split("_")[1])
            clicked_button_reserved_by = user_clicks[btn_index_clicked - 1]["user"]

            if clicked_button_reserved_by == None:
                await update.callback_query.answer()
                context.user_data["user_clicks"][btn_index_clicked - 1]["user"] = "User"
                context.user_data["user_clicks"][btn_index_clicked - 1]["sign"] = "❌"
                context.user_data["user_chance_count"] += 1

                if context.user_data["user_chance_count"] >= 3:
                    user_won = False
                    win_matches = [
                        [1, 2, 3],
                        [1, 4, 7],
                        [4, 5, 6],
                        [2, 5, 8],
                        [3, 6, 9],
                        [7, 8, 9],
                        [1, 5, 9],
                        [3, 5, 7],
                    ]
                    user_choices = []
                    for options in context.user_data["user_clicks"]:
                        if options["user"] == "User":
                            choice = options["index"]
                            user_choices.append(choice)

                    for i in win_matches:
                        user_match = 0
                        for j in i:
                            if j in user_choices:
                                user_match += 1
                        if user_match == 3:
                            user_won = True
                            break

                    if user_won:
                        context.user_data["game_over"] = True
                        context.user_data["user_chance"] = False
                        await update.callback_query.edit_message_text(
                            text="Congratulations! You won the game\nWould you like to play again",
                            reply_markup=create_tictactoe_keyboard(
                                context.user_data["user_clicks"]
                            ),
                        )
                        return

                if _is_win_impossible(context.user_data["user_clicks"]):  # noqa: F821
                    context.user_data["game_over"] = True
                    context.user_data["user_chance"] = False
                    await update.callback_query.edit_message_text(
                        text="Game Draw\nWould you like to play again?",
                        reply_markup=create_tictactoe_keyboard(
                            context.user_data["user_clicks"]
                        ),
                    )
                    return

                await update.callback_query.edit_message_text(
                    text=f"You chose button index: {btn_index_clicked}\nPlease wait for me to respond!",
                    reply_markup=create_tictactoe_keyboard(
                        context.user_data["user_clicks"]
                    ),
                )
                context.user_data["user_chance"] = False

                await asyncio.sleep(2)

                already_chosen_indexes = []
                for clicks in user_clicks:
                    if clicks["user"] != None:
                        already_chosen_indexes.append(clicks["index"])
                available_choices = tuple(
                    set(range(1, 10)) - set(already_chosen_indexes)
                )

                if not available_choices:
                    context.user_data["game_over"] = True
                    await update.callback_query.edit_message_text(
                        text="Game Draw\nWould you like to play again?",
                        reply_markup=create_tictactoe_keyboard(
                            context.user_data["user_clicks"]
                        ),
                    )
                    return

                bot_chosen_index = random.choice(available_choices)
                context.user_data["user_clicks"][bot_chosen_index - 1]["user"] = "Bot"
                context.user_data["user_clicks"][bot_chosen_index - 1]["sign"] = "⭕️"
                context.user_data["bot_chance_count"] += 1
                await update.callback_query.edit_message_text(
                    text=f"I have chosen button index {bot_chosen_index}",
                    reply_markup=create_tictactoe_keyboard(
                        context.user_data["user_clicks"]
                    ),
                )

                if context.user_data["bot_chance_count"] >= 3:
                    bot_won = False
                    win_matches = [
                        [1, 2, 3],
                        [1, 4, 7],
                        [4, 5, 6],
                        [2, 5, 8],
                        [3, 6, 9],
                        [7, 8, 9],
                        [1, 5, 9],
                        [3, 5, 7],
                    ]
                    bot_choices = []
                    for options in context.user_data["user_clicks"]:
                        if options["user"] == "Bot":
                            choice = options["index"]
                            bot_choices.append(choice)

                    for i in win_matches:
                        bot_match = 0
                        for j in i:
                            if j in bot_choices:
                                bot_match += 1
                        if bot_match == 3:
                            bot_won = True
                            break

                    if bot_won:
                        context.user_data["game_over"] = True
                        await update.callback_query.edit_message_text(
                            text="The bot has won the game.\nWould you like to play again?",
                            reply_markup=create_tictactoe_keyboard(
                                context.user_data["user_clicks"]
                            ),
                        )
                        return

                if is_win_impossible(context.user_data["user_clicks"]):
                    context.user_data["game_over"] = True
                    await update.callback_query.edit_message_text(
                        text="Game Draw\nWould you like to play again?",
                        reply_markup=create_tictactoe_keyboard(
                            context.user_data["user_clicks"]
                        ),
                    )
                    return

                context.user_data["user_chance"] = True
            else:
                await update.callback_query.answer(
                    text=f"This option has already been chosen by {clicked_button_reserved_by}\nPlease choose another!",
                    show_alert=True,
                )
                return
        else:
            await update.callback_query.answer(
                text="This is not your chance, wait for yours!", show_alert=True
            )

    elif update.callback_query.data == "reset_game":
        await update.callback_query.answer()
        context.user_data["user_clicks"] = [
            {"user": None, "index": i, "sign": "♦️"} for i in range(1, 10)
        ]
        context.user_data["user_chance"] = True
        context.user_data["user_chance_count"] = 0
        context.user_data["bot_chance_count"] = 0
        context.user_data["game_over"] = False
        await update.callback_query.edit_message_text(
            text="Resetted the Game,\nClick the button again to start playing!",
            reply_markup=create_tictactoe_keyboard(),
        )
        return
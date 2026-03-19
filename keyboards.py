# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import TABLES
import db


def lobby_keyboard() -> InlineKeyboardMarkup:
    letters_by_table = db.get_letters_by_table_from_users()
    rows = []

    for t in TABLES:
        letters = letters_by_table.get(t, [])
        if letters:
            suffix = " [" + ",".join(letters) + "]"
        else:
            suffix = ""
        text = f"{t}{suffix}"
        rows.append(
            [InlineKeyboardButton(text=text, callback_data=f"table:{t}")]
        )

    rows.append(
        [InlineKeyboardButton(text="🚪 Покинуть стол / лобби", callback_data="leave_lobby")]
    )

    return InlineKeyboardMarkup(inline_keyboard=rows)

def in_session_keyboard() -> InlineKeyboardMarkup:
    """
    Клавиатура, когда пользователь уже за столом.
    Пока только одна кнопка — ранний выход.
    """
    rows = [
        [InlineKeyboardButton(text="🚪 Покинуть стол", callback_data="leave_table_early")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)

def rating_keyboard(session_id: int, target_user_id: int) -> InlineKeyboardMarkup:
    buttons = []
    for i in range(1, 11):
        buttons.append(
            InlineKeyboardButton(
                text=str(i),
                callback_data=f"rate:{session_id}:{target_user_id}:{i}",
            )
        )
    rows = [buttons[:5], buttons[5:]]
    return InlineKeyboardMarkup(inline_keyboard=rows)

def rating_keyboard_step(prefix: str, session_id: int, target_user_id: int) -> InlineKeyboardMarkup:
    """
    prefix: 'rate', 'ratehuman', 'ratelead'
    callback_data: f'{prefix}:{session_id}:{target_user_id}:{score}'
    """
    buttons = []
    for i in range(1, 11):
        buttons.append(
            InlineKeyboardButton(
                text=str(i),
                callback_data=f"{prefix}:{session_id}:{target_user_id}:{i}",
            )
        )
    rows = [buttons[:5], buttons[5:]]
    return InlineKeyboardMarkup(inline_keyboard=rows)
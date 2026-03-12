# states.py
from aiogram.fsm.state import State, StatesGroup


class ChatStates(StatesGroup):
    IN_LOBBY = State()
    IN_SESSION = State()
    FILL_SURVEY = State()

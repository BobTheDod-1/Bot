# ai_player.py
from typing import Dict
from agent import API, SimpleAgent
from config import AI_PLAYERS

api = API()
simple_agent = SimpleAgent(api)


class AIPlayer:
    def __init__(self, user_id: int, letter: str):
        self.user_id = user_id
        self.letter = letter

    async def on_message(self, table_session_id: int, from_user_id: int, text: str) -> str:
        # у агента отдельная история на каждую сессию стола
        session_key = f"table_{table_session_id}_{self.user_id}"
        resp = await simple_agent.get_response(session_key, text)
        return resp["response"]


def build_ai_users() -> Dict[int, AIPlayer]:
    """
    Создаёт AI_PLAYERS агентов с user_id -1, -2, ...
    Буквы им назначит сама БД через assign_new_letter_if_needed.
    Здесь letter — чисто для отладки.
    """
    ai_instances: Dict[int, AIPlayer] = {}
    for i in range(AI_PLAYERS):
        uid = -1 - i   # -1, -2, -3...
        letter = f"AI{i+1}"
        ai_instances[uid] = AIPlayer(uid, letter)
    return ai_instances


AI_INSTANCES: Dict[int, AIPlayer] = build_ai_users()
AI_USER_IDS = list(AI_INSTANCES.keys())

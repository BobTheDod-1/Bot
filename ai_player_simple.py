# ai_player_simple.py
from typing import Dict
from agent import API, SimpleAgent

api = API()
simple_agent = SimpleAgent(api)


class SimpleAIPlayer:
    """
    Игрок-агент, который внутри использует твой SimpleAgent.
    """

    def __init__(self, user_id: int):
        self.user_id = user_id

    async def on_message(
        self,
        table_session_id: int,
        from_user_id: int,
        text: str,
        is_dialog_start: bool = False,
    ) -> str:
        # отдельная история на каждую сессию стола и агента
        session_key = f"table_{table_session_id}_{self.user_id}"

        if is_dialog_start:
            # специальный стартовый промпт вместо обычного текста
            user_text = (
                "Ты только что впервые сел за столик поговорить с другими студентами. "
                "Начни диалог с нейтрального короткого вопроса или комментария."
            )
        else:
            user_text = text

        resp = await simple_agent.get_response(session_key, user_text)
        return resp["response"]


def build_simple_ai_users(count: int) -> Dict[int, SimpleAIPlayer]:
    """
    Создаёт count простых агентов с user_id -1, -2, ...
    """
    ai_instances: Dict[int, SimpleAIPlayer] = {}
    for i in range(count):
        uid = -1 - i   # -1, -2, -3...
        ai_instances[uid] = SimpleAIPlayer(uid)
    return ai_instances

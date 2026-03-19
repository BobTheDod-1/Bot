# ai_player_moral.py
from typing import Dict, List
import numpy as np

from config import MORAL_BASE_VIRTUAL_ID, AI_AGENT_VIRTUAL_ID
from emotions.models import emotion_model, EMOTIONS
from emotions.analyzer import analyze_emotion_vector, analyze_emotions_per_target
from moral_schemas.manager import MoralSchemaManager
from utils.gpt_client import gpt_request
import db


class MoralAIPlayer:
    def __init__(self, user_id: int, virtual_id: int):
        self.user_id = user_id          # user_id в боте (отрицательный)
        self.virtual_id = virtual_id    # виртуальный ID в модели эмоций
        self.schema_manager = MoralSchemaManager()

    async def on_message(self, session_id: int, from_user_id: int, text: str, participants: List[int]) -> str:
        """
        Адаптация твоего process_message под контекст стола:
        - формируем virtual_id'ы для участников;
        - анализируем эмоции и обновляем emotion_model;
        - проверяем схемы;
        - если схема сработала и агент участник — берём last_action_text;
        - иначе — fallback-ответ через gpt_request.
        """

        # 1. user_id -> virtual_id
        user_to_virtual: Dict[int, int] = {}
        for uid in participants:
            if uid == self.user_id:
                user_to_virtual[uid] = self.virtual_id
            else:
                user_to_virtual[uid] = abs(uid)

        sender_virtual_id = user_to_virtual[from_user_id]

        # 2. Анализ эмоций по аналогии с твоим analyze_emotions_per_target
        target_virtual_ids = [user_to_virtual[uid] for uid in participants if uid != self.user_id]
        emotions_per_target = await analyze_emotions_per_target(text, target_virtual_ids)

        for target_virtual_id in target_virtual_ids:
            emotion_vector = emotions_per_target.get(
                target_virtual_id,
                np.zeros(len(EMOTIONS)),
            )

            # Автор -> адресат
            emotion_model.update_relation(sender_virtual_id, target_virtual_id, emotion_vector.tolist())

            # Зеркальная реакция адресат -> автор
            mirrored_emotion_vector = emotion_vector * 0.5
            emotion_model.update_relation(target_virtual_id, sender_virtual_id, mirrored_emotion_vector.tolist())

        # 3. Проверка моральных схем
        all_virtual_ids = list(user_to_virtual.values())
        all_participants = [
            {"virtual_id": user_to_virtual[uid], "telegram_id": None}
            for uid in participants
        ]

        # очищаем last_action_text перед вызовом
        if hasattr(self.schema_manager, "last_action_text"):
            self.schema_manager.last_action_text = None

        schema_activated = await self.schema_manager.check_and_activate_schemas(
            all_virtual_ids,
            all_participants,
            bot=None,  # внутри manager не надо отправлять в Telegram
        )

        # 4. Если схема отработала и агент был автором действия
        reply = getattr(self.schema_manager, "last_action_text", None)
        if schema_activated and reply:
            return reply.strip()

        # 5. Fallback — простой ответ через gpt_request
        system_prompt = """Ты — студент в новом коллективе. 
Говори естественно, без формальностей. Не веди себя вежливо, веди себя нейтрально.
НЕ используй эмодзи, markdown и специальное форматирование.
Отвечай кратко — максимум 1-2 предложения."""
        prompt = f"Собеседники за столом написали: {text}\n\nТвой ответ:"
        response = await gpt_request(prompt, system_prompt)
        if response:
            return response.strip()
        return "Интересно, давай обсудим дальше."


def build_moral_ai_users(count: int, start_user_id: int) -> Dict[int, MoralAIPlayer]:
    instances: Dict[int, MoralAIPlayer] = {}
    for i in range(count):
        uid = start_user_id - i      # -101, -102, ...
        virtual_id = MORAL_BASE_VIRTUAL_ID + i
        instances[uid] = MoralAIPlayer(uid, virtual_id)
    return instances

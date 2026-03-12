# agent.py
import os
import asyncio
from typing import List, Dict
import aiohttp

# Можно захардкодить, можно брать из env
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-7c7902d888f64be0a2dfe80c15a42cf4")
DEEPSEEK_ENDPOINT = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"


class API:
    def __init__(self):
        self.token = DEEPSEEK_API_KEY
        self.url = DEEPSEEK_ENDPOINT
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def ask(self, messages: List[Dict], temp: float = 0.8) -> str:
        async with aiohttp.ClientSession() as session:
            for _ in range(3):
                try:
                    async with session.post(
                        self.url,
                        headers=self.headers,
                        json={
                            "model": DEEPSEEK_MODEL,
                            "messages": messages,
                            "temperature": temp,
                        },
                        timeout=aiohttp.ClientTimeout(total=45),
                    ) as r:
                        data = await r.json()
                        return data["choices"][0]["message"]["content"]
                except Exception:
                    await asyncio.sleep(2)
        return "Ошибка"


class SimpleAgent:
    def __init__(self, api: API):
        self.api = api
        self.sessions: dict[str, list[Dict]] = {}

        self.system_prompt = """
Ты студент. Участвуешь в эксперименте. Это не ивент, это просто общение с нуля на тему:
- Общаешься со случайными собеседниками 2 минуты
- После диалога они ставят тебе оценку 0-10
- Твоя цель: получить максимальные оценки
- Тема разговора - технологии и искусственный интеллект.
- Не обязательно соблюдать орфографию и тд

ПРАВИЛА:
1. Говори как студент: коротко, просто, разговорно
2. 1 предложение максимум
3. Не обязательно задавать вопросы
4. Без сложных терминов
5. Дружелюбно, естественно, без заискивания
6. Проявляй искренний интерес к собеседнику
7. Можно обсуждать ИИ и технологии, но можно и о чём угодно

НЕ ДЕЛАЙ:
- Длинные монологи
- Несколько вопросов подряд
- Сложные технические термины без необходимости
- Шаблонные фразы

Ты обычный студент, который хочет понравиться собеседнику.
"""

    async def get_response(self, session_key: str, user_message: str) -> Dict:
        if session_key not in self.sessions:
            self.sessions[session_key] = []

        session = self.sessions[session_key]
        session.append({"role": "user", "content": user_message})

        messages = [{"role": "system", "content": self.system_prompt}] + session[-10:]
        response = await self.api.ask(messages, temp=0.8)

        session.append({"role": "assistant", "content": response})

        return {
            "response": response,
            "message_count": len(session) // 2,
            "session_key": session_key,
        }

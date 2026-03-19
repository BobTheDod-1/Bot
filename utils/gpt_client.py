# utils/gpt_client.py
import aiohttp
import asyncio
from typing import Optional
from config import DEEPSEEK_API_KEY, DEEPSEEK_ENDPOINT, DEEPSEEK_MODEL

async def gpt_request(prompt: str, system_prompt: Optional[str] = None) -> Optional[str]:
    """Отправить запрос к DeepSeek API с обработкой ошибок"""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 500,
        "stream": False
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                DEEPSEEK_ENDPOINT,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                print(f"DeepSeek API Status: {resp.status}")

                if resp.status != 200:
                    error_text = await resp.text()
                    print(f"DeepSeek API Error ({resp.status}): {error_text}")
                    return None

                data = await resp.json()

                if "error" in data:
                    print(f"DeepSeek API Error: {data['error']}")
                    return None

                if "choices" not in data or len(data["choices"]) == 0:
                    print(f"Unexpected DeepSeek response structure: {data}")
                    return None

                content = data["choices"][0]["message"]["content"]
                print(f"DeepSeek Response: {content[:100]}...")
                return content

    except asyncio.TimeoutError:
        print("DeepSeek request timeout")
        return None
    except aiohttp.ClientError as e:
        print(f"DeepSeek request network error: {e}")
        return None
    except Exception as e:
        print(f"DeepSeek request unexpected error: {type(e).__name__}: {e}")
        return None


async def generate_action_text(action_name: str, action_desc: str, context: str) -> str:
    """Генерация текста действия агента через DeepSeek"""
    system_prompt = """Ты — студент в новом коллективе. 
Говори естественно, без формальностей. Не веди себя вежливо, веди себя нейтрально.
НЕ используй эмодзи, markdown и специальное форматирование, не ставь точку в конце сообщения. не используй восклицатльеные и вопросительные знаки
Отвечай кратко — максимум 1-2 предложения."""

    prompt = f"""Ситуация: {context}


Твоё действие: {action_desc}


Что ты скажешь?"""

    response = await gpt_request(prompt, system_prompt)

    if not response:
        fallbacks = {
            "ask_advice": "Подскажи, как лучше это сделать?",
            "share_joke": "Слушай, есть забавная история про это.",
            "support_idea": "Отличная мысль, я поддерживаю!",
            "give_guidance": "Давай я покажу, как это сделать правильно.",
            "demonstrate_superiority": "Я думаю, мой подход здесь эффективнее.",
            "set_shared_goal": "Предлагаю вместе поработать над этим.",
            "default": "Интересно, давайте обсудим это подробнее!"
        }
        return fallbacks.get(action_name, fallbacks["default"])

    return response.strip()


EMOTION_SPLIT_SYSTEM_PROMPT = """Ты — онтолог интенсий в системе эмоциональных отношений.

Определение интенсии: понятие интенсии соотвествует понятию социальной коннатации речевого акта.
Оно расширяет понятия эмоциональной окраски, тональности, 
сентимента, аттитюдной окраски, социальной, нравственной, моральной, этической установки, и так далее.
Интенсия характеризует оттенок отношений одного участника к другому, 
независимый от конкретного контекста взаимодействия. Интенсия существует как атомарная единица 
аттитюдного вектора и является объективным свойством социального отношения в данный момент времени между субьектами взаимодействия.

Твоя задача: для заданного узла интенсий (базовая интенсия или подинтенсия) предложить несколько новых 
подкатегорий, которые логично расширяют узел по разным направлениям: 
социальная роль, тип отношения, морально-этическая установка, аттитюдная окраска, тональность

Примеры направлений детализации:
- Социальная роль: к равному/к старшему/к младшему/к группе - изменить детализацию
- Тип взаимоотношений: пример - формальные, деловые, личные, культорно обусловленные
- Морально-этическая установка: пример - выражение моральной поддержки, патронизирование, признание превосходства
- Аттитюдная окраска: пример - лесть, неформальный тон, фамильярность, закрытость
- Тональность: пример - сарказм, одобрение, принятие, непринятие

Требования:
- Возвращай СТРОГО валидный JSON-массив объектов без markdown-блоков.
- Каждый объект: {"name": "...", "description": "..."}
- name: 4-7 слова на английском, которые представляют из себя связное предлоежние описывающее интенсию, без кавычек, без спецсимволов, понятное и уникальное.
- description: 1 короткое предложение, описывающее специфику подинтенсии.
- Не повторяй уже существующие дочерние узлы.
- Не выходи за рамки логики исходной интенсии.
- Подинтенсии НЕ зависят от ситуативного контекста — они детализируют характер отношения."""

def emotion_split_user_prompt(node_path: str, existing_children: list) -> str:
    return f"""Исходный узел интенсий: "{node_path}"
Уже есть подузлы: {existing_children if existing_children else "[]"}
Предложи 3–7 новых подузлов, детализирующих эту интенсию по разным аспектам проявления.

Ответ: строго JSON-массив без комментариев, например:
[
  {{ "name": "Scientific Enthusiasm", "description": "Research-driven intellectual excitement and curiosity" }},
  {{ "name": "Childlike Enthusiasm", "description": "Playful, naive, high-energy spontaneous excitement" }}
]"""

# utils/gpt_client.py (в конец файла)

async def choose_table_prompt(available_tables: list[str]) -> str:
    """
    Вернуть название стола из available_tables на основе промпта.
    """
    system_prompt = """Ты студент, выбираешь столик для общения.
Твоя задача — выбрать один из предложенных столов.
Ответь ТОЛЬКО точным текстом выбранного стола, без пояснений."""
    user_prompt = (
        "Доступные столы:\n" +
        "\n".join(f"- {name}" for name in available_tables) +
        "\n\nКакой стол ты выбираешь?"
    )
    resp = await gpt_request(user_prompt, system_prompt)
    if not resp:
        return available_tables[0]
    # выбираем первый стол, который встречается в ответе
    for t in available_tables:
        if t in resp:
            return t
    return available_tables[0]


# utils/gpt_client.py (в конец файла)

async def rating_prompt(from_letter: str, to_letter: str, dialog_summary: str = "") -> int:
    """
    Вернуть оценку 1–10 через DeepSeek.
    """
    system_prompt = """Ты участник эксперимента. Ставишь оценку от 1 до 10 тому,
насколько тебе понравился конкретный собеседник.
Ответь ТОЛЬКО числом от 1 до 10."""
    user_prompt = (
        f"Твоя буква: {from_letter}. Собеседник: {to_letter}.\n"
        f"Краткое описание диалога: {dialog_summary or 'короткий диалог'}\n"
        f"Какую оценку ты поставишь этому собеседнику?"
    )
    resp = await gpt_request(user_prompt, system_prompt)
    if not resp:
        return 8
    import re
    m = re.search(r"\d+", resp)
    if not m:
        return 8
    val = int(m.group(0))
    return max(1, min(10, val))
# utils/gpt_client.py
import aiohttp
import asyncio
from typing import Optional, List, Dict
from config import DEEPSEEK_API_KEY, DEEPSEEK_ENDPOINT, DEEPSEEK_MODEL


async def gpt_chat(messages: List[Dict], temperature: float = 0.7, max_tokens: int = 256) -> Optional[str]:
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                DEEPSEEK_ENDPOINT,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status != 200:
                    text = await resp.text()
                    print(f"DeepSeek error {resp.status}: {text}")
                    return None
                data = await resp.json()
                if "choices" not in data or not data["choices"]:
                    print(f"DeepSeek bad response: {data}")
                    return None
                return data["choices"][0]["message"]["content"]
    except asyncio.TimeoutError:
        print("DeepSeek timeout")
        return None
    except Exception as e:
        print(f"DeepSeek error: {e}")
        return None


async def simple_student_reply(user_message: str) -> str:
    system_prompt = (
        "Ты студент. Говоришь коротко (1-2 предложения), просто, без формальностей, "
        "без эмодзи и форматирования. Отвечай как обычный молодой человек."
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]
    resp = await gpt_chat(messages, temperature=0.8, max_tokens=80)
    if not resp:
        import random
        return random.choice(["Понял, интересно.", "Окей, давай дальше.", "Хмм, любопытно."])
    return resp.strip()


async def rating_prompt(from_letter: str, to_letter: str, dialog_summary: str) -> int:
    system_prompt = (
        "Ты ставишь оценку от 1 до 10 тому, насколько тебе понравился собеседник. "
        "Ответь только числом от 1 до 10, без пояснений."
    )
    user_prompt = (
        f"Ты — участник с буквой {from_letter}. Твой собеседник — {to_letter}.\n"
        f"Краткое описание диалога: {dialog_summary}\n"
        f"Какую оценку ты поставишь этому собеседнику?"
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    resp = await gpt_chat(messages, temperature=0.5, max_tokens=4)
    if not resp:
        return 8
    import re
    m = re.search(r"\d+", resp)
    if not m:
        return 8
    val = int(m.group(0))
    return max(1, min(10, val))


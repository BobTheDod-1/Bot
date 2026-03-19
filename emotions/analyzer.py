# emotions/analyzer.py
import json
import re
import numpy as np
from typing import Dict

from emotions.models import EMOTIONS  # список имён эмоций
from emotions.models import EMOTION_INDEX
from utils.gpt_client import gpt_request


def _clean_json_markdown(raw: str) -> str:
    """
    Чистилка для DeepSeek-ответов:
    - убирает ```json ``` обёртку,
    - берёт только самый внешний {...},
    - экранирует одинарные кавычки внутри ключей (A person's work -> A person\"s work),
    - выкидывает хвост после последней закрывающей скобки.
    """
    s = raw.strip()

    # сносим ```json / ``` обёртку, если есть
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
        if "```" in s:
            s = s.split("```", 1)[0]

    # берём только подстроку от первого '{' до последнего '}'
    start = s.find("{")
    end = s.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return ""

    s = s[start : end + 1]

    # DeepSeek иногда возвращает ключи с одинарной кавычкой, типа:
    # "Acknowledge a person\'s work": 0,
    # 正альная форма JSON — только двойные кавычки.
    # Самый простой фикс: убрать backslash перед одинарной кавычкой внутри строк.
    s = s.replace("\\'", "'")

    # и на всякий случай — заменить "person's" -> "person\"s" внутри строк ключей
    s = re.sub(r"\"([^\"]*?)'([^\"]*?)\"", r'"\1\\"\2"', s)

    return s


async def analyze_emotion_vector(message_text: str) -> np.ndarray:
    """Анализ эмоционального вектора сообщения (общий)."""
    system_prompt = (
        "Ты эксперт по анализу эмоций.\n"
        f"Доступные эмоции: {', '.join(EMOTIONS)}.\n"
        'Верни ТОЛЬКО JSON в формате {"emotion_name": value}, где value от 0 до 1.\n'
        "Положительные значения означают наличие эмоции, отрицательные — противоположную.\n"
        "Никаких комментариев, только JSON."
    )

    prompt = f'Проанализируй эмоции в сообщении: "{message_text}"'

    response = await gpt_request(prompt, system_prompt)

    if not response:
        # fallback — твой базовый вектор
        vec = np.zeros(len(EMOTIONS))
        if "Open" in EMOTION_INDEX:
            vec[EMOTION_INDEX["Open"]] = 10
        if "Respectful" in EMOTION_INDEX:
            vec[EMOTION_INDEX["Respectful"]] = 5
        return vec

    cleaned = _clean_json_markdown(response)

    if not cleaned:
        print(f"[EMOTION_ANALYZER] JSON not found, response='{response[:200]}'")
        return np.zeros(len(EMOTIONS))

    try:
        data: Dict[str, float] = json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"[EMOTION_ANALYZER] JSON parse error: {e}, cleaned='{cleaned[:200]}'")
        return np.zeros(len(EMOTIONS))
    except Exception as e:
        print(f"[EMOTION_ANALYZER] Unexpected parse error: {type(e).__name__}: {e}")
        return np.zeros(len(EMOTIONS))

    vec = np.zeros(len(EMOTIONS))
    for emotion, value in data.items():
        if emotion in EMOTION_INDEX:
            try:
                vec[EMOTION_INDEX[emotion]] = float(value)
            except Exception:
                continue

    return vec

async def analyze_emotions_per_target(
    message_text: str,
    target_virtual_ids: List[int],
) -> Dict[int, np.ndarray]:
    """
    Анализ эмоций per target: возвращает словарь target_id -> вектор эмоций.
    Ожидаемый ответ DeepSeek: JSON вида {"<target_id>": {"emotion": value, ...}, ...}
    """
    if not target_virtual_ids:
        return {}

    targets_str = ", ".join(str(tid) for tid in target_virtual_ids)

    system_prompt = (
        "Ты эксперт по анализу эмоций в диалоге.\n"
        f"Доступные эмоции: {', '.join(EMOTIONS)}.\n"
        "Для каждого участника из списка верни JSON вида:\n"
        '{\n  "2": {"emotion_name": value, ...},\n  "1000": {...}\n}\n'
        "Где ключи — target_id (строкой), значения — словари эмоций.\n"
        "Никаких комментариев, только JSON."
    )

    prompt = (
        f'Сообщение: "{message_text}".\n'
        f"Нужно оценить эмоции автора сообщения к каждому из участников с ID: [{targets_str}]."
    )

    response = await gpt_request(prompt, system_prompt)
    result: Dict[int, np.ndarray] = {}

    if not response:
        return {tid: np.zeros(len(EMOTIONS)) for tid in target_virtual_ids}

    cleaned = _clean_json_markdown(response)
    if not cleaned:
        print(f"[EMOTION_ANALYZER] per_target JSON not found, response='{response[:200]}'")
        return {tid: np.zeros(len(EMOTIONS)) for tid in target_virtual_ids}

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"[EMOTION_ANALYZER] per_target JSON parse error: {e}, cleaned='{cleaned[:200]}'")
        return {tid: np.zeros(len(EMOTIONS)) for tid in target_virtual_ids}
    except Exception as e:
        print(f"[EMOTION_ANALYZER] per_target unexpected parse error: {type(e).__name__}: {e}")
        return {tid: np.zeros(len(EMOTIONS)) for tid in target_virtual_ids}

    for tid in target_virtual_ids:
        vec = np.zeros(len(EMOTIONS))
        target_key = str(tid)
        target_emotions = data.get(target_key, {})

        if isinstance(target_emotions, dict):
            for emotion, value in target_emotions.items():
                if emotion in EMOTION_INDEX:
                    try:
                        vec[EMOTION_INDEX[emotion]] = float(value)
                    except Exception:
                        continue

        result[tid] = vec

    return result
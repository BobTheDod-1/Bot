

# config.py

BOT_TOKEN = "8420459030:AAGbOQumou6rIaclaiNofxblNttqfkx2rn8"

TABLES = [
    "🍇 Стол 1",
    "🍇 Стол 2",
    "🍇 Стол 3",
]

TABLE_SIZE = 2          # сейчас по 2 человека за стол
SESSION_DURATION = 30   # время общения в секундах

DEEPSEEK_API_KEY = "sk-7c7902d888f64be0a2dfe80c15a42cf4"
DEEPSEEK_ENDPOINT = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"

# Кол-во агентов
AI_SIMPLE_PLAYERS = 2   # «голый дипсик»
AI_MORAL_PLAYERS = 1    # моральные агенты

# Виртуальные ID для моральных агентов (эмоции/схемы)
# Здесь задаём базовое значение, дальше для каждого moral-агента
# будет virtual_id = MORAL_BASE_VIRTUAL_ID + i
MORAL_BASE_VIRTUAL_ID = 1000
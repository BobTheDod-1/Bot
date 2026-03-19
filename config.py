# config.py

BOT_TOKEN = "8420459030:AAGbOQumou6rIaclaiNofxblNttqfkx2rn8"

TABLES = [
    "🍇 Стол 1",
    "🍇 Стол 2",
    "🍇 Стол 3",
    "🍇 Стол 4",
    "🍇 Стол 5",
    "🍇 Стол 6",
]

TABLE_SIZE = 2          # людей+агентов за столом
SESSION_DURATION = 120   # время общения в секундах

DEEPSEEK_API_KEY = "sk-7c7902d888f64be0a2dfe80c15a42cf4"
DEEPSEEK_ENDPOINT = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"

# Кол-во агентов
AI_SIMPLE_PLAYERS = 1   # «голый дипсик» (SimpleAgent)
AI_MORAL_PLAYERS = 1    # моральные агенты

# Базовый virtual_id для моральных агентов (эмоции/схемы)
MORAL_BASE_VIRTUAL_ID = 1000

# Для MoralSchemaManager (если нужно, можешь вынести в отдельный config)
AI_AGENT_VIRTUAL_ID = MORAL_BASE_VIRTUAL_ID  # первый моральный агент
AI_AGENT_REAL_ID = -101  # его user_id в нашем боте (см. ai_moral_player)
ADMIN_ID = None  # сюда можно поставить свой Telegram ID для логов, если нужно

import redis

# Подключение к Redis
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)

def increment_visits() -> int:
    """Увеличивает счётчик посещений на 1 и возвращает новое значение"""
    return redis_client.incr("visits")

def get_visits() -> int:
    """Получает текущее значение счётчика посещений"""
    value = redis_client.get("visits")
    return int(value) if value else 0

def check_redis_connection() -> str:
    """Проверяет подключение к Redis"""
    try:
        if redis_client.ping():
            return "Redis подключён"
    except Exception:
        pass
    return "Redis недоступен"

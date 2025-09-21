import logging
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
MOVIE_STORAGE_FILENAME = "movie-storage.json"
MOVIE_STORAGE_FILEPATH = BASE_DIR / MOVIE_STORAGE_FILENAME

LOG_LEVEL = logging.INFO
LOG_FORMAT: str = (
    "[%(asctime)s.%(msecs)03d] %(module)10s:%(lineno)-3d %(levelname)-7s - %(message)s"
)

# Токены для теста
API_TOKENS: frozenset[str] = frozenset(
    {
        "dLwVIMW5Q6Ghkgl9KjfEJg",
        "IXkkUhb7WDIhed8GXG2a8Q",
    }
)
# Пользователи для теста
USERS_DB: dict[str, str] = {
    "sam": "sampassword",
    "bob": "bobpassword",
}

REDIS_HOST: str = "localhost"
REDIS_PORT: int = 6379
REDIS_DB: int = 0

import os
from typing import Final
from dotenv import load_dotenv

# Загружаем переменные из .env с принудительной перезаписью старого кэша памяти
load_dotenv(override=True)

# Базовые  параметры хостов
BASE_URL: Final[str] = os.getenv("BASE_URL", "https://kinopoisk.ru").strip()
API_BASE_URL: Final[str] = os.getenv(
    "API_BASE_URL", "https://kinopoisk.ru").strip()
POISKKINO_BASE_URL: Final[str] = os.getenv(
    "POISKKINO_BASE_URL", "https://poiskkino.dev").strip()
POISKKINO_API_KEY: Final[str] = os.getenv("POISKKINO_API_KEY", "").strip()
AUTH_START_URL: Final[str] = os.getenv(
    "AUTH_START_URL", "https://kinopoisk.ru").strip()

# Данные учетной записи (телефон/пароль)
TEST_USER_LOGIN: Final[str] = os.getenv("TEST_USER_LOGIN", "").strip()
TEST_USER_PASSWORD: Final[str] = os.getenv("TEST_USER_PASSWORD", "").strip()

# Идентификаторы контента для UI и API
TEST_MOVIE_UI_ID: Final[str] = os.getenv("TEST_MOVIE_UI_ID", "").strip()
TEST_SERIES_UI_ID: Final[str] = os.getenv("TEST_SERIES_UI_ID", "").strip()
TEST_EPISODE_PARAMS: Final[str] = os.getenv("TEST_EPISODE_PARAMS", "").strip()
TEST_MOVIE_API_ID: Final[str] = os.getenv("TEST_MOVIE_API_ID", "").strip()

_poiskkino_movie_id_raw: str = os.getenv("POISKKINO_TEST_MOVIE_ID", "").strip()
POISKKINO_TEST_MOVIE_ID: Final[int] = int(
    _poiskkino_movie_id_raw) if _poiskkino_movie_id_raw else 910473

# Спецификации фильтрации
FILTER_GENRE: Final[str] = os.getenv("FILTER_GENRE", "аниме").strip()
_filter_year_raw: str = os.getenv("FILTER_YEAR", "").strip()
FILTER_YEAR: Final[int] = int(_filter_year_raw) if _filter_year_raw else 2020

import re
from operator import attrgetter

from fastapi import HTTPException
from starlette import status

from api.api_v1.movies.crud import FILMS
from schemas.movie import Movie


TRANSLIT_MAP = {
    "ё": "yo",
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ж": "zh",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "h",
    "ц": "c",
    "ч": "ch",
    "ш": "sh",
    "щ": "shch",
    "ъ": "",
    "ы": "y",
    "ь": "",
    "э": "e",
    "ю": "yu",
    "я": "ya",
}


def prefetch_film(
    slug: str,
) -> Movie:
    film: Movie | None = next(
        (film for film in FILMS if film.slug == slug),
        None,
    )
    if film:
        return film

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )


def generate_id() -> int:
    if FILMS:
        return max(FILMS, key=attrgetter("id")).id + 1
    return 1


def generate_slug(
    text: str,
    sep: str = "-",
) -> str:
    text = text.lower()
    transliterated = "".join(TRANSLIT_MAP.get(char, char) for char in text)

    # Заменяем все не-буквенно-цифровые символы на пробелы
    cleaned = re.sub(r"[^a-z0-9]+", sep, transliterated)

    # Удаляем лишние разделители заменяя их на выбранный
    cleaned = re.sub(f"{sep}+", sep, cleaned).strip(sep)

    return cleaned

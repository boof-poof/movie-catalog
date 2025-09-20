import logging
import re
from typing import Annotated

from fastapi import (
    HTTPException,
    status,
    Request,
    Depends,
)
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from core.config import API_TOKENS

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

UNSAFE_METHODS = frozenset(
    {
        "POST",
        "PUT",
        "DELETE",
        "PATCH",
    }
)
static_api_token = HTTPBearer(
    scheme_name="Static API token",
    description="Описание для токена",
    auto_error=False,
)

log = logging.getLogger(__name__)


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


def is_unsafe_method(method: str) -> bool:
    is_unsafe = method.upper() in UNSAFE_METHODS
    if not is_unsafe:
        log.warning(
            "Метод %s не включен в UNSAFE_METHODS=%s",
            method,
            ", ".join(UNSAFE_METHODS),
        )

    return is_unsafe


def api_token_required_for_unsafe_methods(
    request: Request,
    api_token: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(static_api_token),
    ] = None,
):
    log.info("API token obj: %s", api_token)

    if is_unsafe_method(request.method):
        return

    if not api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API token is required",
        )

    if api_token.credentials not in API_TOKENS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API token",
        )

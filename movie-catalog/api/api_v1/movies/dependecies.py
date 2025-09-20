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
    HTTPBasic,
    HTTPBasicCredentials,
)

from core.config import USERS_DB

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
user_basic_auth = HTTPBasic(
    scheme_name="Basic Auth",
    description="Basic username + password auth",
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


def user_basic_auth_required(
    request: Request,
    credentials: Annotated[
        HTTPBasicCredentials | None,
        Depends(user_basic_auth),
    ] = None,
):
    log.info("User auth credentials: %s", credentials)

    if is_unsafe_method(request.method):
        return

    if (
        credentials
        and credentials.username in USERS_DB
        and USERS_DB[credentials.username] == credentials.password
    ):
        return

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="User credentials required. Invalid username or password.",
        headers={"WWW-Authenticate": "Basic"},
    )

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
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from api.api_v1.movies.redis import redis_tokens
from core.config import (
    USERS_DB,
    REDIS_TOKENS_SET_NAME,
)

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


def validate_api_token(
    api_token: HTTPAuthorizationCredentials,
) -> None:
    if redis_tokens.sismember(
        REDIS_TOKENS_SET_NAME,
        api_token.credentials,
    ):
        return

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API token",
    )


def validate_basic_auth(
    credentials: HTTPBasicCredentials | None,
) -> None:
    if (
        credentials
        and credentials.username in USERS_DB
        and USERS_DB[credentials.username] == credentials.password
    ):
        return None

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password.",
        headers={"WWW-Authenticate": "Basic"},
    )


def api_token_or_user_basic_auth_required_for_unsafe_methods(
    request: Request,
    api_token: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(static_api_token),
    ] = None,
    credentials: Annotated[
        HTTPBasicCredentials | None,
        Depends(user_basic_auth),
    ] = None,
) -> None:
    if is_unsafe_method(request.method):
        if credentials:
            return validate_basic_auth(credentials=credentials)
        if api_token:
            return validate_api_token(api_token=api_token)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API token or basic auth required",
        )
    return None

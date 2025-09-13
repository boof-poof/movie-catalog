from typing import Annotated
from annotated_types import Len

from pydantic import BaseModel


class BaseMovie(BaseModel):
    title: str
    description: str


class MovieCreate(BaseMovie):
    """
    Модель для создания фильма
    """

    title: Annotated[
        str,
        Len(min_length=2, max_length=20),
    ]
    description: Annotated[
        str,
        Len(min_length=2, max_length=200),
    ]


class Movie(BaseMovie):
    """
    Модель фильма
    """

    slug: str

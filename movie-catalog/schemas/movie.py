from typing import Annotated

from annotated_types import Len
from pydantic import (
    BaseModel,
    model_validator,
)

from api.api_v1.movies.dependecies import generate_slug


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
    slug: str | None = None

    @model_validator(mode="after")
    def generate_slug_if_missing(self) -> "MovieCreate":
        """Автоматически генерирует slug если он не указан"""
        if self.slug is None:
            self.slug = generate_slug(self.title)
        return self


class MovieUpdate(BaseMovie):
    """
    Модель для обновления информации о фильме
    """


class MoviePartialUpdate(BaseMovie):
    """
    Модель для частичного обновления информации о фильме
    """

    title: str | None = None
    description: str | None = None


class MovieRead(BaseMovie):
    """
    Модель для чтения данных по фильму
    """

    slug: str


class Movie(BaseMovie):
    """
    Модель фильма
    """

    slug: str
    notes: str | None = None

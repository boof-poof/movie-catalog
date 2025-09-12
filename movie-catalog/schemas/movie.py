from pydantic import BaseModel


class BaseMovie(BaseModel):
    id: int
    title: str
    description: str


class Movie(BaseMovie):
    """
    Модель фильма
    """

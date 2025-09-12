from operator import attrgetter

from fastapi import HTTPException
from starlette import status

from api.api_v1.movies.crud import FILMS
from schemas.movie import Movie


def prefetch_film(
    movie_id: int,
) -> Movie:
    film: Movie | None = next(
        (film for film in FILMS if film.id == movie_id),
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

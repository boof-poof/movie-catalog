from fastapi import (
    HTTPException,
    status,
)

from api.api_v1.movies.storage import FILMS
from schemas.movie import Movie, MovieCreate


def create_movie_obj(movie_data: MovieCreate) -> Movie:
    new_movie = Movie(**movie_data.model_dump())
    FILMS.append(new_movie)
    return new_movie


def get_all_movies() -> list[Movie]:
    return FILMS


def get_movie_by_slug(slug: str) -> Movie | None:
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

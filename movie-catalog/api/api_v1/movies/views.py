from typing import Annotated
from fastapi import (
    Depends,
    APIRouter,
    status,
)

from api.api_v1.movies.crud import FILMS
from api.api_v1.movies.dependecies import prefetch_film, generate_slug
from schemas.movie import Movie, MovieCreate

router = APIRouter(
    prefix="/movies",
    tags=["Movies"],
)


@router.get(
    "/",
    response_model=list[Movie],
)
def read_movies() -> list[Movie]:
    return FILMS


@router.post(
    "/",
    response_model=Movie,
    status_code=status.HTTP_201_CREATED,
)
def create_movie(
    movie_data: MovieCreate,
) -> Movie:
    movie_slug = generate_slug(movie_data.title)
    new_movie = Movie(
        slug=movie_slug,
        **movie_data.model_dump(),
    )
    FILMS.append(new_movie)
    return new_movie


@router.get(
    "/{slug}",
    response_model=Movie,
)
def read_movie(
    film: Annotated[
        Movie,
        Depends(prefetch_film),
    ],
) -> Movie:
    return film

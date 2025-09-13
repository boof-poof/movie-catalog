from typing import Annotated

from fastapi import (
    Depends,
    APIRouter,
    status,
)

from api.api_v1.movies.crud import (
    create_movie_obj,
    get_all_movies,
    get_movie_by_slug,
)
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
    return get_all_movies()


@router.post(
    "/",
    response_model=Movie,
    status_code=status.HTTP_201_CREATED,
)
def create_movie(
    movie_data: MovieCreate,
) -> Movie:
    return create_movie_obj(movie_data)


@router.get(
    "/{slug}",
    response_model=Movie,
)
def read_movie(
    film: Annotated[
        Movie,
        Depends(get_movie_by_slug),
    ],
) -> Movie:
    return film

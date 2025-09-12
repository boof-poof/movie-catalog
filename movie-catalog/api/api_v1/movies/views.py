from typing import Annotated

from fastapi import Depends, APIRouter

from api.api_v1.movies.crud import FILMS
from api.api_v1.movies.dependecies import prefetch_film
from schemas.movie import Movie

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


@router.get(
    "/{movie_id}",
    response_model=Movie,
)
def read_movie(
    film: Annotated[
        Movie,
        Depends(prefetch_film),
    ],
) -> Movie:
    return film

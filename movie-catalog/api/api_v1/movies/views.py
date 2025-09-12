from typing import Annotated
from annotated_types import Len
from fastapi import (
    Depends,
    APIRouter,
    status,
    Form,
)

from api.api_v1.movies.crud import FILMS
from api.api_v1.movies.dependecies import prefetch_film, generate_id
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


@router.post(
    "/",
    response_model=Movie,
    status_code=status.HTTP_201_CREATED,
)
def create_movie(
    movie_id: Annotated[
        int,
        Depends(generate_id),
    ],
    title: Annotated[
        str,
        Len(min_length=2, max_length=20),
        Form(),
    ],
    description: Annotated[
        str,
        Len(min_length=2, max_length=20),
        Form(),
    ],
) -> Movie:
    new_movie = Movie(
        id=movie_id,
        title=title,
        description=description,
    )
    FILMS.append(new_movie)
    return new_movie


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

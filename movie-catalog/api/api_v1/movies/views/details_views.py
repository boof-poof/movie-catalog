from typing import Annotated

from fastapi import (
    Depends,
    APIRouter,
    status,
)

from api.api_v1.movies.crud import get_movie_by_slug, storage
from schemas.movie import (
    Movie,
    MovieUpdate,
    MoviePartialUpdate,
    MovieRead,
)

router = APIRouter(
    prefix="/{slug}",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Movie not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Movie by 'slug' not found",
                    },
                },
            },
        },
    },
)

MovieBySlug = Annotated[
    Movie,
    Depends(get_movie_by_slug),
]


@router.get(
    "/",
    response_model=MovieRead,
)
def read_movie(
    target_movie: MovieBySlug,
) -> Movie:
    return target_movie


@router.put(
    "/",
    response_model=MovieRead,
)
def update_movie(
    target_movie: MovieBySlug,
    target_movie_in: MovieUpdate,
) -> Movie:
    return storage.update(
        movie=target_movie,
        movie_in=target_movie_in,
    )


@router.patch(
    "/",
    response_model=MovieRead,
)
def update_movie_partial(
    target_movie: MovieBySlug,
    target_movie_in: MoviePartialUpdate,
) -> Movie:
    return storage.update_partial(
        movie=target_movie,
        movie_in=target_movie_in,
    )


@router.delete(
    "/",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_short_url(
    target_movie: MovieBySlug,
) -> None:
    storage.delete(movie_in=target_movie)

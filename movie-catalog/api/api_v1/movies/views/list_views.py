from fastapi import (
    APIRouter,
    status,
    Depends,
)

from api.api_v1.movies.crud import (
    storage,
)
from api.api_v1.movies.crud import save_movie_to_storage
from api.api_v1.movies.dependecies import user_basic_auth_required
from schemas.movie import (
    Movie,
    MovieCreate,
    MovieRead,
)

router = APIRouter(
    prefix="/movies",
    tags=["Movies"],
    dependencies=[
        Depends(save_movie_to_storage),
        Depends(user_basic_auth_required),
    ],
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Unauthenticated. Only for unsafe methods.",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Invalid API token",
                    },
                },
            },
        },
    },
)


@router.get(
    "/",
    response_model=list[MovieRead],
)
def read_movies() -> list[Movie]:
    return storage.get()


@router.post(
    "/",
    response_model=MovieRead,
    status_code=status.HTTP_201_CREATED,
)
def create_movie(
    movie_data: MovieCreate,
) -> Movie:
    return storage.create(movie_data)

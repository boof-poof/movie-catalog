from fastapi import (
    APIRouter,
    status,
    Depends,
)

from api.api_v1.movies.crud import (
    storage,
)
from api.api_v1.movies.crud import save_movie_to_storage
from schemas.movie import (
    Movie,
    MovieCreate,
    MovieRead,
)

router = APIRouter(
    prefix="/movies",
    tags=["Movies"],
    dependencies=[Depends(save_movie_to_storage)],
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

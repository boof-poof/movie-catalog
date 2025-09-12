from typing import Annotated
from fastapi import (
    FastAPI,
    Request,
    HTTPException,
    status,
    Depends,
)
from fastapi.responses import HTMLResponse

from schemas.movie import Movie

app = FastAPI(
    title="Movie Catalog",
)


@app.get("/")
def read_root(
    request: Request,
    name: str = "username",
):
    docs_url = request.url.replace(
        path="/docs",
        query="",
    )

    html = f"""
        <html>
            <body>
                <h1>Hello {name}!</h1>
                <h2><a href="{docs_url}">Документация здесь</a></h2>
            </body>
        </html>
        """
    return HTMLResponse(content=html)


FILMS = [
    Movie(
        id=1,
        title="Фильм 1",
        description="Описание фильма 1",
    ),
    Movie(
        id=2,
        title="Фильм 2",
        description="Описание фильма 2",
    ),
]


@app.get(
    "/movies",
    response_model=list[Movie],
)
def read_movies() -> list[Movie]:
    return FILMS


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


@app.get(
    "/movies/{movie_id}",
    response_model=Movie,
)
def read_movie(
    film: Annotated[
        Movie,
        Depends(prefetch_film),
    ],
) -> Movie:
    return film

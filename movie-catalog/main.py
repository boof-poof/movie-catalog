from fastapi import (
    FastAPI,
    Request,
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

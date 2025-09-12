from fastapi import (
    FastAPI,
    Request,
)
from fastapi.responses import HTMLResponse

from api import router as api_router

app = FastAPI(
    title="Movie Catalog",
)
app.include_router(api_router)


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

from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.api_v1.movies.crud import storage


@asynccontextmanager
async def lifespan(app: FastAPI) -> None:
    # действия до запуска приложения
    storage.init_storage()
    yield
    # выполняем завершение работы,
    # закрываем соединения, финально сохраняем файлы.

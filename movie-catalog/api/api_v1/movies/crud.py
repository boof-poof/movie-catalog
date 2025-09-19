import logging

from fastapi import (
    HTTPException,
    status,
    BackgroundTasks,
    Request,
)
from pydantic import (
    BaseModel,
    ValidationError,
)

from core.config import (
    MOVIE_STORAGE_FILEPATH,
    MOVIE_STORAGE_FILENAME,
)
from schemas.movie import (
    Movie,
    MovieCreate,
    MovieUpdate,
    MoviePartialUpdate,
)


UNSAFE_METHODS = frozenset(
    {
        "POST",
        "PUT",
        "DELETE",
        "PATCH",
    }
)


log = logging.getLogger(__name__)


def get_movie_by_slug(slug: str) -> Movie | None:
    film: Movie | None = storage.get_by_slug(slug)
    if film:
        return film

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )


def save_movie_to_storage(
    request: Request,
    background_tasks: BackgroundTasks,
) -> None:
    log.info("Входящий запрос методом: %s", request.method)
    yield
    # после yield код для выполнения после покидания view функции
    if request.method not in UNSAFE_METHODS:
        log.warning(
            "Метод %s не включен в UNSAFE_METHODS=%s",
            request.method,
            # set(UNSAFE_METHODS),
            ", ".join(UNSAFE_METHODS),
        )
        return

    log.info("Добавляем фоновую задачу для вызова storage.save_to_file")
    background_tasks.add_task(storage.save_to_file)


class MovieStorage(BaseModel):
    slug_to_movie: dict[str, Movie] = {}

    def save_to_file(self):
        MOVIE_STORAGE_FILEPATH.write_text(self.model_dump_json(indent=4))
        log.info("Сохранили объекты Movie в файл `%s`.", MOVIE_STORAGE_FILENAME)

    @classmethod
    def read_from_file(cls):
        if not MOVIE_STORAGE_FILEPATH.exists():
            log.info("Файла `%s` не существует.", MOVIE_STORAGE_FILENAME)
            return MovieStorage()

        log.info("Чтение данных из файла `%s`.", MOVIE_STORAGE_FILENAME)
        return cls.model_validate_json(MOVIE_STORAGE_FILEPATH.read_text())

    def init_storage(self):
        try:
            data = MovieStorage.read_from_file()
        except ValidationError as error:
            self.save_to_file()
            log.warning(
                "Перезаписан файл хранилища `%s` из-за ошибки валидации: %s.",
                MOVIE_STORAGE_FILENAME,
                error,
            )
            return

        self.slug_to_movie.update(data.slug_to_movie)
        log.info(
            "Данные взяты из файла хранилища `%s`, успешно загружены (%d фильмов).",
            MOVIE_STORAGE_FILENAME,
            len(self.slug_to_movie),
        )

    def get(self) -> list[Movie]:
        log.info("Получен список всех фильмов (%d шт.).", len(self.slug_to_movie))
        return list(self.slug_to_movie.values())

    def get_by_slug(self, slug: str) -> Movie | None:
        movie = self.slug_to_movie.get(slug)
        if movie:
            log.info("Фильм со слагом `%s` найден: `%s`.", slug, movie.title)
        else:
            log.info("Фильм со слагом `%s` не найден.", slug)
        return movie

    def create(self, movie_in: MovieCreate) -> Movie:
        movie = Movie(**movie_in.model_dump())
        self.slug_to_movie[movie.slug] = movie
        log.info("Фильм `%s` (slug=`%s`) создан.", movie.title, movie.slug)
        return movie

    def delete_by_slug(self, slug: str) -> None:
        deleted = self.slug_to_movie.pop(slug, None)
        if deleted:
            log.info("Фильм `%s` (slug=`%s`) удалён.", deleted.title, slug)

    def delete(self, movie_in: Movie) -> None:
        self.delete_by_slug(movie_in.slug)

    def update(self, movie: Movie, movie_in: MovieUpdate) -> Movie:
        for field_name, field_value in movie_in:
            setattr(movie, field_name, field_value)

        log.info("Фильм `%s` (slug=`%s`) обновлён.", movie.title, movie.slug)
        return movie

    def update_partial(
        self,
        movie: Movie,
        movie_in: MoviePartialUpdate,
    ) -> Movie:
        # exclude_none - исключает из результата поля, значение которых равно None.
        # exclude_unset - исключает поля, которые не были явно переданы.
        # exclude_defaults - исключает поля, у которых текущее значение совпадает со значением по умолчанию.
        update_data = movie_in.model_dump(exclude_unset=True)
        for field_name, field_value in update_data.items():
            setattr(movie, field_name, field_value)
        log.info(
            "Фильм `%s` (slug=`%s`) обновлён частично: изменены поля %s.",
            movie.title,
            movie.slug,
            ", ".join(update_data.keys()),
        )
        return movie


storage = MovieStorage()
# movies_data = [
#     {
#         "title": "Побег из Шоушенка",
#         "description": "Банкир несправедливо осуждён и планирует побег из тюрьмы Шоушенк.",
#         "slug": "pobeg-iz-shoushenka",
#     },
#     {
#         "title": "Интерстеллар",
#         "description": "Команда исследователей путешествует сквозь червоточину в космосе в поисках нового дома для человечества.",
#         "slug": "interstellar",
#     },
#     {
#         "title": "Начало",
#         "description": "Профессиональный вор проникает в сны людей, чтобы украсть или внедрить идеи.",
#         "slug": "nachalo",
#     },
#     {
#         "title": "Зелёная миля",
#         "description": "Охранник тюрьмы обнаруживает, что один из заключённых обладает мистическими способностями.",
#         "slug": "zelenaya-milya",
#     },
#     {
#         "title": "Криминальное чтиво",
#         "description": "Переплетённые истории преступников, боксера и пары грабителей.",
#         "slug": "kriminalnoe-chtivo",
#     },
# ]
# for movie_info in movies_data:
#     storage.create(MovieCreate(**movie_info))

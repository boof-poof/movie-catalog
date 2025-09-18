import logging

from fastapi import (
    HTTPException,
    status,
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

log = logging.getLogger(__name__)


def get_movie_by_slug(slug: str) -> Movie | None:
    film: Movie | None = storage.get_by_slug(slug)
    if film:
        return film

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )


class MovieStorage(BaseModel):
    slug_to_movie: dict[str, Movie] = {}

    def save_to_file(self):
        MOVIE_STORAGE_FILEPATH.write_text(self.model_dump_json(indent=4))
        log.info("Сохранили объекты Movie в файл.")

    @classmethod
    def read_from_file(cls):
        if not MOVIE_STORAGE_FILEPATH.exists():
            log.info(
                "Файла `%s` не существует!",
                MOVIE_STORAGE_FILENAME,
            )
            return MovieStorage()

        return cls.model_validate_json(MOVIE_STORAGE_FILEPATH.read_text())

    def init_storage(self):
        try:
            data = MovieStorage.read_from_file()
        except ValidationError as error:
            self.save_to_file()
            log.warning(
                "Перезаписан файл хранилища `%s` из-за ошибки %s.",
                MOVIE_STORAGE_FILENAME,
                error,
            )
            return

        self.slug_to_movie.update(
            data.slug_to_movie,
        )
        log.warning(
            "Восстановлены данные из файла хранилища `%s`",
            MOVIE_STORAGE_FILENAME,
        )

    def get(self) -> list[Movie]:
        return list(self.slug_to_movie.values())

    def get_by_slug(self, slug: str) -> Movie | None:
        return self.slug_to_movie.get(slug)

    def create(self, movie_in: MovieCreate) -> Movie:
        movie = Movie(
            **movie_in.model_dump(),
        )
        self.slug_to_movie[movie.slug] = movie
        self.save_to_file()
        log.info(
            "Фильм `%s` создан",
            movie.title,
        )
        return movie

    def delete_by_slug(self, slug: str) -> None:
        self.slug_to_movie.pop(slug, None)
        self.save_to_file()

    def delete(self, movie_in: Movie) -> None:
        self.delete_by_slug(movie_in.slug)

    def update(
        self,
        movie: Movie,
        movie_in: MovieUpdate,
    ) -> Movie:
        for field_name, field_value in movie_in:
            setattr(movie, field_name, field_value)

        self.save_to_file()
        return movie

    def update_partial(
        self,
        movie: Movie,
        movie_in: MoviePartialUpdate,
    ) -> Movie:
        # exclude_none - исключает из результата поля, значение которых равно None.
        # exclude_unset - исключает поля, которые не были явно переданы.
        # exclude_defaults - исключает поля, у которых текущее значение совпадает со значением по умолчанию.
        for field_name, field_value in movie_in.model_dump(exclude_unset=True).items():
            setattr(movie, field_name, field_value)

        self.save_to_file()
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

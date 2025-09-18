from fastapi import HTTPException
from pydantic import BaseModel
from starlette import status

from schemas.movie import (
    Movie,
    MovieCreate,
    MovieUpdate,
    MoviePartialUpdate,
)


class MovieStorage(BaseModel):
    slug_to_movie: dict[str, Movie] = {}

    def get(self) -> list[Movie]:
        return list(self.slug_to_movie.values())

    def get_by_slug(self, slug: str) -> Movie | None:
        return self.slug_to_movie.get(slug)

    def create(self, movie_in: MovieCreate) -> Movie:
        movie = Movie(
            **movie_in.model_dump(),
        )
        self.slug_to_movie[movie.slug] = movie
        return movie

    def delete_by_slug(self, slug: str) -> None:
        self.slug_to_movie.pop(slug, None)

    def delete(self, movie_in: Movie) -> None:
        self.delete_by_slug(movie_in.slug)

    def update(
        self,
        movie: Movie,
        movie_in: MovieUpdate,
    ) -> Movie:
        for field_name, field_value in movie_in:
            setattr(movie, field_name, field_value)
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
        return movie


storage = MovieStorage()
storage.create(
    MovieCreate(
        title="Побег из Шоушенка",
        description="Банкир несправедливо осуждён и планирует побег из тюрьмы Шоушенк.",
        slug="pobeg-iz-shoushenka",
    )
)
storage.create(
    MovieCreate(
        title="Интерстеллар",
        description="Команда исследователей путешествует сквозь червоточину в космосе в поисках нового дома для человечества.",
        slug="interstellar",
    )
)
storage.create(
    MovieCreate(
        title="Начало",
        description="Профессиональный вор проникает в сны людей, чтобы украсть или внедрить идеи.",
        slug="nachalo",
    )
)
storage.create(
    MovieCreate(
        title="Интерстеллар",
        description="Команда исследователей путешествует сквозь червоточину в космосе в поисках нового дома для человечества.",
        slug="interstellar",
    )
)
storage.create(
    MovieCreate(
        title="Зелёная миля",
        description="Охранник тюрьмы обнаруживает, что один из заключённых обладает мистическими способностями.",
        slug="zelenaya-milya",
    )
)
storage.create(
    MovieCreate(
        title="Криминальное чтиво",
        description="Переплетённые истории преступников, боксера и пары грабителей.",
        slug="kriminalnoe-chtivo",
    )
)


def get_movie_by_slug(slug: str) -> Movie | None:
    film: Movie | None = storage.get_by_slug(slug)
    if film:
        return film

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )

import secrets
from abc import ABC, abstractmethod


class AbstractTokenHelper(ABC):

    @abstractmethod
    def token_exists(
        self,
        token: str,
    ) -> bool:
        """
        Проверка существует ли токен
        :param token:
        :return:
        """

    @abstractmethod
    def add_token(
        self,
        token: str,
    ) -> None:
        """
        Сохранение токена в хранилище
        :param token:
        :return:
        """

    @classmethod
    def generate_token(cls) -> str:
        return secrets.token_urlsafe(16)

    def generate_and_save_token(self) -> str:
        token = self.generate_token()
        self.add_token(token)
        return token

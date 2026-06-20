from datetime import datetime
from logging import Logger
from typing import Any, Optional
from httpx import Response

from api_hh.logger_config import logger_config
from api_hh.api_client import ApiClient
from api_hh.my_types_lib import Manager
from api_hh.utils import get_now_timestamp


class AuthManager(ApiClient):
    """Авторизация для HH API"""

    def __init__(
        self,
        base_url: str = "api.hh.ru",
        manager: Optional[Manager] = None,
        headers: Optional[ApiClient.HeadersType] = None,
    ) -> None:
        """Объявление подкласса AutManager

        Args:
            base_url (Optional[str], optional): Url типа "api.hh.ru" Deafaults to "api.hh.ru"
            manager (Optional[Manager], optional): Класс Manager. Если не указывать, то запрос будет без авторизации
            headers (ApiClient.DictType, optional): Хедеры
        """

        self.manager: Optional[Manager] = manager
        self.headers: Optional[ApiClient.HeadersType] = headers

        # if manager:
        self.headers: Optional[ApiClient.HeadersType] = self.generate_headers(
            manager=manager
        )

        self.base_url: str = base_url

        self.logger: Logger = logger_config

        super().__init__(base_url=self.base_url, headers=self.headers)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[ApiClient.ParamsType] = None,
        data: Optional[ApiClient.DataType] = None,
        json: Any = None,
        headers: Optional[ApiClient.HeadersType] = None,
        subaddr: str = "",
    ) -> Response:
        """Оборачивает функцию, добавляя проверку сессии

        Args:
            method (str): CRUD метод
            endpoint (str): Эндпоинт
            subaddr (Optional[str], optional): Доп адрес типо "api" если y нас допустим self.base_url = "hh.ru"
            params (ApiClient.DictType], optional): Парамметры
            data (ApiClient.DictType, optional): Инфа
            json (ApiClient.DictType, optional): json
            headers (ApiClient.DictType, optional): Хедеры

        Returns:
            Response: Ответ
        """

        try:
            response: Response = super()._request(
                method=method,
                endpoint=endpoint,
                subaddr=subaddr,
                params=params,
                data=data,
                json=json,
                headers=headers,
            )
            return response

        except Exception as exp:
            if self.manager:
                self.check_tokens(manager=self.manager)
                try:
                    response = super()._request(
                        method=method,
                        endpoint=endpoint,
                        subaddr=subaddr,
                        params=params,
                        data=data,
                        json=json,
                        headers=self.headers,
                    )

                    return response

                except Exception as exp:
                    self.logger.error(msg=exp)
                    raise Exception(exp)

            self.logger.error(msg=exp)
            raise Exception(exp)

    @staticmethod
    def generate_headers(manager: Manager | None) -> ApiClient.HeadersType:
        """Генерирует хедеры запроса

        Args:
            access_token (str): Токен менеджера

        Returns:
            dict[str, str]: Хедеры
        """

        name: str = "resume_search"
        version: str = "1.0"
        email: str = "Personal_info_deleted"

        headers: dict[str, str] = {
            "HH-User-Agent": f"{name}/{version} ({email})",
        }

        if manager:
            headers["Authorization"] = f"Bearer {manager.access_token}"

        return headers

    def check_tokens(self, manager: Optional[Manager]) -> None:
        manager: Manager = self.process_manager(manager=self.manager)
        headers: ApiClient.HeadersType = self.generate_headers(manager=manager)
        self.set_headers(headers=headers)

    def process_manager(self, manager: Manager) -> Manager:
        """Проверяет актуальность токенов менеджера и перезаписывает его

        Args:
            manager (Manager): Менеджер с неизвестным статусом токенов

        Raises:
            Exception: Получить новые токены невозможно (неверный входной refresh token)

        Returns:
            Manager: Менеджер с действительными токенами
        """

        if self.validate_token(manager=manager):
            return manager
        else:
            try:
                new_access, new_refresh, expires = self.create_new_tokens(
                    refresh_token=manager.refresh_token
                )
                manager.access_token = new_access
                manager.refresh_token = new_refresh
                manager.expires = expires

                self.manager = manager

                # TODO: Переделать логику резервного файла
                with open(file="reserve.txt", mode="a", encoding="utf-8") as f:
                    f.write(
                        f"{datetime.now().strftime('%H:%M:%S %d/%m')}\n{manager.fio}\n{new_access}\n{new_refresh}\n\n"
                    )

                return manager
            except Exception as exp:
                self.logger.error(msg=f"\nОшибка на менеджере {manager.fio}: {exp}")
                raise Exception(f"\nОшибка на менеджере {manager.fio}: {exp}")

    def create_new_tokens(self, refresh_token: str) -> tuple[str, str, int]:
        """Получает и возвращает новый access и refresh token'ы

        Args:
            refresh_token (str): refresh token

        Returns:
            tuple[str, str, int]: (access token, refresh token, expires)
        """

        response: Response = ApiClient(base_url="api.hh.ru", headers=self.headers).post(
            endpoint="token",
            params={"grant_type": "refresh_token", "refresh_token": refresh_token},
        )

        items: dict[str, dict[str, Any]] = response.json()

        new_access: Any = items.get("access_token")
        new_refresh: Any = items.get("refresh_token")
        to_expires: Any = items.get("expires_in")
        expires: int = get_now_timestamp() + to_expires

        return new_access, new_refresh, expires

    def validate_token(self, manager: Manager) -> bool:
        """Проверяет access token на действительность

        Args:
            access_token (str): access token

        Returns:
            bool: Действителен/Просрочен
        """

        try:
            ApiClient(base_url="api.hh.ru").get(endpoint="me", headers=self.headers)
            return True
        except Exception as exp:
            self.logger.error(msg=f"\nОшибка на менеджере {manager.fio}: {exp}")
            return False

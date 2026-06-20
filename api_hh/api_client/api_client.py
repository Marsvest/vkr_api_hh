from httpx import Response, Client

from typing import Any, List, Mapping, Optional, Sequence, Tuple, Union

from api_hh.my_types_lib import SmartSleep


class ApiClient:
    """Класс CRUD методов"""

    HeadersType = Union[
        Mapping[str, str],
        Sequence[Tuple[str, str]],
    ]

    DataType = Mapping[str, Any]

    PrimitiveData = Optional[Union[str, int, float, bool]]

    ParamsType = Union[
        Mapping[str, Union[PrimitiveData, Sequence[PrimitiveData]]],
        List[Tuple[str, PrimitiveData]],
        Tuple[Tuple[str, PrimitiveData], ...],
        str,
        bytes,
    ]

    def __init__(self, base_url: str, headers: Optional[HeadersType] = None) -> None:
        """Объявление класса ApiClient

        Args:
            base_url (str): Url типа "api.hh.ru"
            headers (DictType, optional): Хедеры.
        """

        self.base_url: str = base_url
        self.headers: Optional[
            Union[
                Mapping[str, str],
                Sequence[Tuple[str, str]],
            ]
        ] = headers

    @SmartSleep(secs=10, max_tries=2, alert=True)
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[ParamsType] = None,
        data: Optional[DataType] = None,
        json: Optional[Any] = None,
        headers: Optional[HeadersType] = None,
        subaddr: str = "",
    ) -> Response:
        """Выполнение HTTP-запроса с обработкой ошибок

        Args:
            method (str): CRUD метод
            endpoint (str): Эндпоинт
            subaddr (str, optional): Доп адрес типо "api" если у нас допустим self.base_url = "hh.ru"
            params (DictType, optional): Парамметры
            data (DictType, optional): Инфа
            json (DictType, optional): json
            headers (DictType, optional): Хедеры

        Returns:
            Response: Ответ
        """

        url: str = (
            f"https://{subaddr}.{self.base_url}/{endpoint}"
            if subaddr
            else f"https://{self.base_url}/{endpoint}"
        )

        headers = headers if headers or headers == {} else self.headers

        with Client() as client:
            response: Response = client.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json,
                headers=headers,
                timeout=10.0,
                follow_redirects=True,
            )

            response.raise_for_status()

        return response

    def get(
        self,
        endpoint: str,
        subaddr: str = "",
        params: Optional[ParamsType] = None,
        headers: Optional[HeadersType] = None,
    ) -> Response:
        """GET запрос

        Args:
            endpoint (str): Эндпоинт
            subaddr (str, optional): Доп адрес типо "api" если у нас допустим self.base_url = "hh.ru"
            params (DictType, optional): Параметры
            headers (DictType, optional): Хедеры

        Returns:
            Response: Ответ
        """

        response: Response = self._request(
            method="GET",
            endpoint=endpoint,
            subaddr=subaddr,
            params=params,
            headers=headers,
        )
        return response

    def post(
        self,
        endpoint: str,
        subaddr: str = "",
        params: Optional[ParamsType] = None,
        data: Optional[DataType] = None,
        json: Optional[Any] = None,
        headers: Optional[HeadersType] = None,
    ) -> Response:
        """POST запрос

        Args:
            endpoint (str): Эндпоинт
            subaddr (str, optional):  Доп адрес типо "api" если у нас допустим self.base_url = "hh.ru"
            params (DictType, optional): Параметры
            data (DictType, optional): Инфа
            json (DictType, optional): json
            headers (DictType, optional): Хедеры

        Returns:
            Response: Ответ
        """

        response: Response = self._request(
            method="POST",
            endpoint=endpoint,
            subaddr=subaddr,
            params=params,
            data=data,
            json=json,
            headers=headers,
        )

        return response

    def put(
        self,
        endpoint: str,
        subaddr: str = "",
        data: Optional[DataType] = None,
        json: Optional[Any] = None,
        headers: Optional[HeadersType] = None,
    ) -> Response:
        """PUT запрос

        Args:
            endpoint (str): Эндпоинт
            subaddr (str, optional):  Доп адрес типо "api" если у нас допустим self.base_url = "hh.ru". Defaults to "".
            data (DictType, optional): Инфа. Defaults to "".
            json (DictType, optional): json. Defaults to "".
            headers (DictType, optional): Хедеры. Defaults to "".

        Returns:
            Response: Ответ
        """

        response: Response = self._request(
            method="PUT",
            endpoint=endpoint,
            subaddr=subaddr,
            data=data,
            json=json,
            headers=headers,
        )

        return response

    def delete(
        self,
        endpoint: str,
        subaddr: str = "",
        params: Optional[ParamsType] = None,
        headers: Optional[HeadersType] = None,
    ) -> Response:
        """DELETE запрос

        Args:
            endpoint (str): Эндпоинт
            subaddr (str, optional):  Доп адрес типо "api" если у нас допустим self.base_url = "hh.ru"
            params (DictType, optional): Параметры
            headers (DictType, optional): Хедеры

        Returns:
            Response: Ответ
        """

        response: Response = self._request(
            method="DELETE",
            endpoint=endpoint,
            subaddr=subaddr,
            params=params,
            headers=headers,
        )

        return response

    def set_headers(self, headers: Optional[HeadersType]) -> None:
        self.headers = headers

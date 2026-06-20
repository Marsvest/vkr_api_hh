from dataclasses import dataclass
from time import sleep
from typing import Any, Callable, Optional
from httpx import HTTPStatusError

from api_hh.my_types_lib import format_error


class MaxTries(Exception):
    """Ошибка максимального количества попыток

    Args:
        Exception (MaxTries): Достигнуто максимальное количество попыток
    """

    pass


@dataclass
class Answer:
    """Тип данных для хранения результата выполнения функции и ошибки"""

    result: Optional[Any] = None
    exception: Optional[Exception] = None


def try_exception() -> Callable[[Callable[..., Any]], Callable[[], Answer]]:
    """Оборачивает функцию в try-except конструкцию

    Returns:
        Callable[[Callable], Callable[[], Answer]]: Обёрнутая функция
    """

    def wrap(function: Callable[..., Any]) -> Callable[[], Answer]:
        def execute() -> Answer:
            try:
                result: Any = function()
                return Answer(result=result)
            except Exception as e:
                if isinstance(e, HTTPStatusError):
                    if e.response.status_code != 429:
                        return Answer(exception=format_error(exp=e))

                return Answer(exception=e)

        return execute

    return wrap


class SmartSleep:
    def __init__(self, secs: int = 60, max_tries: int = 0, alert: bool = False) -> None:
        """Оборачивает функцию в "умную задержку"

        Args:
            secs (int, optional): Начальные секунды задержки. Defaults to 60.
            max_tries (int, optional): Максимальное количество попыток. Defaults to 0.
            alert_func (Optional[Callable], optional): Future. Defaults to None.
        """
        self.secs: int = secs
        self.max_tries: int = max_tries
        self.alert: bool = alert

    def __call__(self, func: Callable[..., Any]) -> Callable[..., Any]:
        """Отработка вызова функции
        Args:
            func (Callable): Целевая функция
        Returns:
            Callable: Функция обёрнутая в "умную задержку"
        """

        def wrapped_function(*args: Any, **kwargs: Any) -> Any:
            wrapped_func: Callable[[], Answer] = try_exception()(
                lambda: func(*args, **kwargs)
            )
            return self._iter_sleep(
                wrapped_func=wrapped_func,
                secs=self.secs,
                max_tries=self.max_tries,
                try_i=1,
            )

        return wrapped_function

    def _iter_sleep(
        self,
        wrapped_func: Callable[[], Answer],
        secs: int,
        max_tries: int,
        try_i: int,
    ) -> Any:
        """Вызов итерации задержки

        Args:
            wrapped_func (Callable[[], Answer]): Обёрнутая функция
            secs (int): Начальные секунды задержки
            max_tries (int): Максимальное количество попыток
            try_i (int): Номер попытки

        Raises:
            MaxTries: Достигнуто максимальное количество попыток

        Returns:
            Any: Результат выполнения функции (если успешен)
        """
        if max_tries > 0 and try_i > max_tries:
            return Exception("Достигнуто максимальное количество попыток")

        answer: Answer = wrapped_func()

        if answer.exception is None:
            return answer.result

        sleep_secs: int = secs * try_i
        if self.alert:
            print(f"Задержка {sleep_secs} секунд...")

        sleep(sleep_secs)
        try_i += 1
        return self._iter_sleep(
            wrapped_func=wrapped_func, secs=secs, max_tries=max_tries, try_i=try_i
        )

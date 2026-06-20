from functools import wraps
import os
from typing import ParamSpec, Callable, TypeVar, Any
from bs4 import BeautifulSoup
from datetime import datetime, timedelta, timezone

P = ParamSpec("P")
T = TypeVar("T")


def clean_text(raw_text: str) -> str:
    """Очищает текст от html тегов

    Args:
        raw_text (str): Текст с тегами

    Returns:
        str: Текст без тегов
    """

    return BeautifulSoup(markup=raw_text, features="html.parser").get_text()


def create_folder(path: str) -> None:
    """Создает папку по пути, если она не существует

    Args:
        path (str): /путь/название_папки
    """

    if not os.path.exists(path=path):
        os.mkdir(path=path)


def get_nowtime_msk() -> datetime:
    """Возвращает текущее время UTC+3 (MSK)

    Returns:
        datetime: Текущее время
    """

    return datetime.now(tz=timezone(offset=timedelta(hours=3))).replace(tzinfo=None)


def extract_name_from_array(array: list[dict[str, str]]) -> list[str]:
    """Извлекает "имя" из массива. Убирает "неразрывный пробел"

    Args:
        array (list[dict[str, str]]): Массив

    Returns:
        list[str]: Имена
    """

    return [item.get("name", "").replace("\xa0", " ") for item in array]


def get_now_timestamp() -> int:
    """Получение текущего времени

    Returns:
        int: Время
    """

    return int(datetime.now(tz=timezone.utc).timestamp())


def check_manager_strict(func: Callable[P, T]) -> Callable[P, T | None]:
    """Декоратор проверки менеджера"""

    @wraps(wrapped=func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T | None:
        try:
            # Явно получаем self из аргументов
            self: object = args[0]

            # Используем явный cast и проверку hasattr для безопасности
            self_any: Any = self

            # Проверяем наличие session и manager через hasattr
            if (
                hasattr(self_any, "session")
                and hasattr(self_any.session, "manager")
                and self_any.session.manager is not None
            ):
                return func(*args, **kwargs)
            else:
                print(
                    f"Функцию {self_any.__class__.__name__}.{func.__name__} нельзя вызвать без manager"
                )
                return None
        except AttributeError as e:
            # Более информативное сообщение об ошибке
            print(f"Ошибка доступа к атрибуту в {func.__name__}: {e}")
            raise

    return wrapper

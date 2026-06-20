from typing import Any, Optional
from api_hh.auth_manager import AuthManager
from api_hh.utils import check_manager_strict


class ManagerRoute:
    """Класс для работы Api с вакансиями"""

    def __init__(self, session: AuthManager) -> None:
        """Объявление класса VacancyRoute

        Args:
            session (AuthManager): Сессия менеджера
        """

        self.session: AuthManager = session

    @check_manager_strict
    def ids(self, managers_fio: list[str]) -> Optional[list[str]]:
        """Возвращает список айди менеджеров по указанным ФИО

        Args:
            managers_fio (list[str]): Список ФИО

        Returns:
            list[str]: Список айди менеджеров
        """

        try:
            raw_items: dict[str, dict[str, Any]] = self.session.get(
                endpoint=f"employers/{self.session.manager.company_id}/managers"  # type: ignore #TODO
            ).json()
            items: Any = raw_items.get("items")

            managers_ids: Optional[list[str]] = [
                item.get("id", None)
                for item in items
                if item.get("full_name") in managers_fio
            ]

            return managers_ids
        except Exception:
            return []

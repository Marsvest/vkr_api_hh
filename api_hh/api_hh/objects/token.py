from typing import Any, Optional

from api_hh.auth_manager import AuthManager
from api_hh.utils import check_manager_strict


class TokenRoute:
    """Класс для работы Api с токенами"""

    def __init__(self, session: AuthManager) -> None:
        """Объявление класса TokenRoute

        Args:
            session (AuthManager): Сессия менеджера
        """

        self.session: AuthManager = session

    @check_manager_strict
    def count(self) -> Optional[int]:
        """Возвращает баланс токенов для запросов

        Returns:
            int: Количество токенов
        """

        try:
            items: dict[str, Any] = self.session.get(
                endpoint=f"employers/{self.session.manager.company_id}/services/payable_api_actions/active"  # type: ignore #TODO
            ).json()
            balance: int = sum(
                [
                    item.get("balance", None).get("actual", None)
                    for item in items.get("items", None)
                ]
            )

            return balance

        except Exception:
            return None

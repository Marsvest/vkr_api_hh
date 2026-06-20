from typing import Optional

from api_hh.auth_manager import AuthManager
from api_hh.api_hh import VacancyRoute, ResumeRoute, TokenRoute, ManagerRoute
from api_hh.my_types_lib import Manager

# Правила бойцовского клуба:
# 1) Класс API_HH получает только менеджера
# 2) Классы Resume, Vacancy и др. находятся внутри API_HH (но не наследуются от него)
# 3) Объекты классов сессии не плодятся бесконечно в каждом элементе, а проходят через один (API_HH) (опционально)


class ApiHh:
    """Класс работы с Api hh.ru"""

    def __init__(
        self,
        manager: Optional[Manager] = None,
    ) -> None:
        """Объявление класса ApiHh

        Args:
            manager (Optional[Manager], optional): Менеджер
        """

        self.session = AuthManager(manager=manager)
        self.vacancy = VacancyRoute(session=self.session)
        self.resume = ResumeRoute(session=self.session)
        self.token = TokenRoute(session=self.session)
        self.manager = ManagerRoute(session=self.session)

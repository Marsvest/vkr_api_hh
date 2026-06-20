import json
from time import sleep
from typing import Any, Literal, Optional

from api_hh.auth_manager import AuthManager
from api_hh.my_types_lib import Resume, Vacancy
from api_hh.utils import check_manager_strict, clean_text


class ResumeRoute:
    """Класс для работы Api с резюме"""

    def __init__(self, session: AuthManager) -> None:
        """Объявление класса ResumeRoute

        Args:
            session (AuthManager): Сессия менеджера
        """

        self.session: AuthManager = session

    @check_manager_strict
    def get_full(self, resume_id: str) -> Optional[Resume]:
        """Возвращает данные для обработки резюме

        Args:
            resume_id (str): Айди резюме

        Returns:
            Optional[Resume]: Данные для обработки
        """

        try:
            full_items: dict[str, Any] = self.session.get(
                endpoint=f"resumes/{resume_id}"
            ).json()
            skill_set: Optional[list[str]] = full_items.get("skill_set", None)
            skill_set = skill_set if skill_set else []

            skills: Optional[str] = full_items.get("skills", None)
            skills = skills if skills else ""

            raw_experience: list[dict[str, str]] = full_items.get("experience", None)

            last_work: Optional[str] = ""

            experience: list[str] = []

            if raw_experience:
                try:
                    experience = [
                        clean_text(raw_text=i.get("description", ""))
                        for i in raw_experience
                    ]
                except Exception as e:
                    print(e)
                    experience = [i.get("description", "") for i in raw_experience]
                last_work = raw_experience[0].get("company", "")
            else:
                experience = []

            link: str = full_items.get("alternate_url", None)
            pdf_link: str = full_items.get("download", None)["pdf"]["url"]
            rtf_link: str = full_items.get("download", None)["rtf"]["url"]

            resume: Resume = Resume(
                id=resume_id,
                link=link,
                pdf_link=pdf_link,
                rtf_link=rtf_link,
                skills=skill_set,
                experience=experience,
                last_work=last_work.lower(),
                personal_info=skills,
                raw=json.dumps(obj=full_items),
            )
            return resume

        except Exception:
            return None

    @check_manager_strict
    def params_for_search(
        self,
        vacancy: Vacancy,
        need_flyout: bool,
        count: int,
        page: int,
        add_params: dict[str, Any] = {},
    ) -> dict[str, Any]:
        """Поиск с парамметрами

        Args:
            vacancy (Vacancy): Вакансия
            count (int): Количество получаемых резюме (макс 100)
            page (int): Страница выборки по count элементов
            add_params: dict[str, Any] = {}

        Returns:
            dict[str, dict[dict]]: Резюме
        """

        try:
            params: dict[str, Any] = {
                **{
                    "per_page": count,
                    "page": page,
                },
                **add_params,
            }

            if params.get("area", False):
                params["text"] = vacancy.name
            else:
                params["vacancy_id"] = vacancy.id

            if need_flyout:
                params["schedule"] = "flyInFlyOut"

            raw_resumes: dict[str, Any] = self.session.get(
                endpoint="resumes", params=params
            ).json()

            return raw_resumes

        except Exception:
            return {}

    @check_manager_strict
    def search(
        self,
        vacancy: Vacancy,
        need_flyout: bool = False,
        count: int = 50,
        page: int = 0,
        add_params: dict[str, Any] = {},
    ) -> list[Resume]:
        """Ищет резюме по заданным параметрам

        Args:
            vacancy (Vacancy): Вакансия
            need_flyout (bool, optional): Необходимость вахтового метода
            count (int, optional): Количество получаемых резюме (макс 100)
            page (int, optional): Страница выборки по count элементов
            add_params: dict[str, Any] = {}

        Returns:
            list[Resume]: Список Resume
        """

        try:
            raw_resumes: Optional[dict[str, Any]] = self.params_for_search(
                vacancy=vacancy,
                count=count,
                page=page,
                need_flyout=need_flyout,
                add_params=add_params,
            )

            resumes: list[Resume] = []
            items: Optional[dict[Any, Any]] = None

            if raw_resumes:
                items = raw_resumes.get("items", None)

            if not items:
                return resumes

            for raw_resume in items:
                resume: Optional[Resume] = self.get_full(
                    resume_id=raw_resume.get("id", None)
                )
                sleep(1.5)

                if resume is not None:
                    resumes.append(resume)

            return resumes

        except Exception:
            return []

    @check_manager_strict
    def ids(
        self,
        vacancy: Vacancy,
        need_flyout: bool = False,
        count: int = 50,
        page: int = 0,
        add_params: dict[str, Any] = {},
    ) -> list[str]:
        """Ищет id резюме по заданным параметрам

        Args:
            vacancy (Vacancy): Вакансия
            need_flyout (bool, optional): Необходимость вахтового метода
            count (int, optional): Количество получаемых резюме (макс 100)
            page (int, optional): Страница выборки по count элементов
            add_params: dict[str, Any] = {}

        Returns:
            list[Resume]: Список id
        """

        try:
            raw_resumes: Optional[dict[str, Any]] = self.params_for_search(
                vacancy=vacancy,
                count=count,
                page=page,
                need_flyout=need_flyout,
                add_params=add_params,
            )

            items: Optional[dict[Any, Any]] = None

            if raw_resumes:
                items = raw_resumes.get("items", None)

            if not items:
                return []

            resume_ids: Optional[list[str]] = [item.get("id", None) for item in items]

            return resume_ids

        except Exception:
            return []

    @check_manager_strict
    def negotiations(self, vacancy_id: int | str) -> list[Resume]:
        """Возвращает нерассмотренные резюме, которые откликнулись на вакансию

        Args:
            vacancy_id (int | str): Айди вакансии

        Returns:
            list[Resume]: Список резюме
        """

        try:
            items: dict[str, Any] = self.session.get(
                endpoint=f"negotiations/response?vacancy_id={vacancy_id}&status=active"
            ).json()
            raw_resumes: list[Any] = [
                item.get("resume") for item in items.get("items", None)
            ]

            resumes: list[Resume] = []
            for raw_resume in raw_resumes:
                resume: Optional[Resume] = self.get_full(
                    resume_id=raw_resume.get("id", None)
                )
                sleep(1.5)

                if resume is not None:
                    resumes.append(resume)

            return resumes

        except Exception:
            return []

    @check_manager_strict
    def download(
        self, resume_link: str, format: Literal["pdf", "rtf"] = "pdf"
    ) -> Optional[bytes]:
        """Возвращает бинарные данные для дальнейшей записи в файл (.pdf или .rtf)

        Args:
            resume_link (str): Резюме ссылка

        Returns:
            butes: pdf
        """

        try:
            if format == "pdf":
                return self.session.get(
                    endpoint=resume_link.split(sep=f"https://{self.session.base_url}/")[
                        1
                    ]
                ).content
            elif format == "rtf":
                return self.session.get(
                    endpoint=resume_link.split(sep=f"https://{self.session.base_url}/")[
                        1
                    ]
                ).content

        except Exception:
            return None

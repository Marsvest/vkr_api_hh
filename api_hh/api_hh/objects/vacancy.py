from datetime import datetime
import json
from typing import Any, Optional
from time import sleep

from httpx import Response

from api_hh.auth_manager import AuthManager
from api_hh.my_types_lib import LightVacancy, Vacancy, TimeSection
from api_hh.utils import (
    clean_text,
    extract_name_from_array,
    get_nowtime_msk,
    check_manager_strict,
)


class VacancyRoute:
    """Класс для работы Api с вакансиями"""

    def __init__(self, session: AuthManager) -> None:
        """Объявление класса VacancyRoute

        Args:
            session (Optional[AuthManager]): Сессия менеджера
        """

        self.session: AuthManager = session

    def get(self, vacancy_id: int | str) -> Optional[Vacancy]:
        """Возвращает вакансию

        Args:
            vacancy_id (int | str): Айди вакансии


        Returns:
            Optional[Vacancy]: Вакансия
        """

        try:
            response: Response = self.session.get(endpoint=f"vacancies/{vacancy_id}")
            items: dict[str, Any] = response.json()

            area: dict[str, Any] = items.get("area", None)
            if area:
                area_id: Optional[int] = area.get("id", None)
                area_name: Optional[str] = area.get("name", None)
                area_object: Vacancy.Area = Vacancy.Area(id=area_id, name=area_name)
            else:
                area_object: Vacancy.Area = Vacancy.Area()

            name: str = items.get("name", None)

            salary: dict[str, Any] = items.get("salary", None)
            if salary:
                salary_from: int = (
                    salary.get("from", None) if salary.get("from", None) else 0
                )
                salary_to: int = salary.get("to", None) if salary.get("to", None) else 0
                salary_currency: str = salary.get("currency", None)
                salary_object: Vacancy.Salary = Vacancy.Salary(
                    from_=salary_from, to=salary_to, currency=salary_currency
                )
            else:
                salary_object: Vacancy.Salary = Vacancy.Salary()

            type_name: str = items.get("type", None).get("name", None)
            published_at: datetime = datetime.fromisoformat(
                items.get("published_at", None)
            ).replace(tzinfo=None)
            alternate_url: str = items.get("alternate_url", None)

            employer: dict[str, Any] = items.get("employer", None)
            if employer:
                employer_name: str = employer.get("name", None)
                employer_alternate_url: str = employer.get("alternate_url", None)
                employer_object: Vacancy.Employer = Vacancy.Employer(
                    name=employer_name, alternate_url=employer_alternate_url
                )
            else:
                employer_object: Vacancy.Employer = Vacancy.Employer()

            schedule_name: str = (
                items.get("schedule", None).get("name", None)
                if items.get("schedule", None)
                else ""
            )

            need_flyout: bool = (
                True
                if items.get("employment_form", None).get("id", None)
                == "FLY_IN_FLY_OUT"
                else False
            )

            professional_roles_name: list[str] = extract_name_from_array(
                array=items.get("professional_roles", None)
            )

            experience_name: str = items.get("experience", None).get("name", None)

            employment_name: str = (
                items.get("employment", None).get("name", None)
                if items.get("employment", None)
                else ""
            )

            work_format: list[str] = extract_name_from_array(
                array=items.get("work_format", None)
            )
            working_hours: list[str] = extract_name_from_array(
                array=items.get("working_hours", None)
            )
            work_schedule_by_days: list[str] = extract_name_from_array(
                array=items.get("work_schedule_by_days", None)
            )

            description: str = clean_text(raw_text=items.get("description", None))
            skills: list[str] = extract_name_from_array(
                array=items.get("key_skills", None)
            )

            address: dict[str, float] = items.get("address", None)
            lat: Optional[float] = None
            lng: Optional[float] = None

            if address:
                lat = address.get("lat", None)
                lng = address.get("lng", None)

            coords: Optional[Vacancy.Coords] = None

            if lat and lng:
                coords = Vacancy.Coords(lat=lat, lng=lng)

            create_time: datetime = get_nowtime_msk()

            vacancy: Vacancy = Vacancy(
                id=int(vacancy_id),
                area=area_object,
                name=name,
                salary=salary_object,
                type_name=type_name,
                published_at=published_at,
                alternate_url=alternate_url,
                employer=employer_object,
                schedule_name=schedule_name,
                professional_roles_name=professional_roles_name,
                experience_name=experience_name,
                employment_name=employment_name,
                work_format=work_format,
                working_hours=working_hours,
                work_schedule_by_days=work_schedule_by_days,
                description=description,
                skills=skills,
                create_time=create_time,
                work_coords=coords if coords else None,
                need_flyout=need_flyout,
                raw=json.dumps(obj=items),
            )

            return vacancy

        except Exception:
            self.session.logger.error(msg=f"Ошибка в вакансии: {vacancy_id}")
            return None

    def search(self, time_section: TimeSection, count: int) -> list[str]:
        """Возвращает список айди вакансий в временном промежутке

        Args:
            time_section (TimeSection): Временной промежуток
            count (int): Количество

        Returns:
            list[str]: Айди вакансий
        """

        try:
            all_ids: list[str] = []

            for page in range(0, count // 100 + 1):
                page_ids: list[str] = self.get_page(
                    time_section=time_section, page=page
                )
                all_ids += page_ids
                sleep(1.5)

            return all_ids

        except Exception:
            return []

    def count(self, time_section: TimeSection) -> int:
        """Возвращает количество вакансий в временном промежутке

        Args:
            time_section (TimeSection): Временной промежуток

        Returns:
            int: Количество вакансий
        """

        try:
            data: dict[str, Any] = self.session.get(
                endpoint="vacancies",
                params={
                    # "industry": self.industries_ids,
                    "date_from": str(object=time_section.start_date),
                    "date_to": str(object=time_section.end_date),
                },
            ).json()
            count: int = data.get("found", None)

            return count

        except Exception:
            self.session.logger.info(msg="Поиск вывел 0")
            return 0

    def get_page(self, time_section: TimeSection, page: int = 0) -> list[str]:
        """Возвращает aйди вакансий

        Args:
            time_section (TimeSection): Временной промежуток
            page (int, optional): Номер страницы. Defaults to 0

        Returns:
            list[str]: Айди вакансий
        """

        try:
            data: dict[str, Any] = self.session.get(
                endpoint="vacancies",
                params={
                    # TODO ??
                    # "industry": self.industries_ids,
                    "date_from": str(object=time_section.start_date),
                    "date_to": str(object=time_section.end_date),
                    "per_page": 100,
                    "page": page,
                },
            ).json()

            items: list[dict[str, Any]] = data.get("items", None)
            vacancies_ids: list[str] = [
                str(object=item.get("id", None)) for item in items
            ]

            return vacancies_ids

        except Exception:
            return []

    @check_manager_strict
    def get_self_light(self) -> Optional[list[LightVacancy]]:
        """Возвращает вакансии текующего менеджера (без доп. информации)

        Returns:
            list[LightVacancy]: Вакансии без important
        """

        try:
            manager_vacancies: list[LightVacancy] = []
            active_vacancies_response: Response = self.session.get(
                endpoint=f"employers/{self.session.manager.company_id}/vacancies/active",  # type: ignore #TODO
                params={"per_page": 50},
            )

            active_vacancies: dict[str, Any] = active_vacancies_response.json()

            archive_vacancies_response: Response = self.session.get(
                endpoint=f"employers/{self.session.manager.company_id}/vacancies/archived"  # type: ignore #TODO
            )

            archive_vacancies: dict[str, Any] = archive_vacancies_response.json()

            items: list[dict[str, Any]] = active_vacancies.get(
                "items", None
            ) + archive_vacancies.get("items", None)

            if items:
                for item in items:
                    id: int = item.get("id", None)
                    name: str = item.get("name", None)
                    region_id: str = item.get("area", None).get("id", None)
                    region: str = item.get("area", None).get("name", None)
                    url: str = item.get("alternate_url", None)
                    archived: bool = item.get("archived", None)

                    light_vacancy = LightVacancy(
                        id=id,
                        name=name,
                        area=(LightVacancy.Area(id=int(region_id), name=region)),
                        alternate_url=url,
                        archived=archived,
                    )
                    manager_vacancies.append(light_vacancy)
            else:
                manager_vacancies = []

            return manager_vacancies

        except Exception:
            return []

    @check_manager_strict
    def get_self(self) -> Optional[list[Optional[Vacancy]]]:
        """Возвращает вакансии текующего менеджера

        Returns:
            list[Vacancy]: Вакансии
        """

        try:
            manager_vacancies: list[Optional[Vacancy]] = []
            light_vacancies: Optional[list[LightVacancy]] = self.get_self_light()

            if light_vacancies:
                for light_vacancy in light_vacancies:
                    new_session = VacancyRoute(session=AuthManager())
                    vacancy: Optional[Vacancy] = new_session.get(
                        vacancy_id=light_vacancy.id
                    )

                    if vacancy:
                        manager_vacancies.append(vacancy)
                    else:
                        vacancy: Optional[Vacancy] = self.get(
                            vacancy_id=light_vacancy.id
                        )

                        if vacancy:
                            manager_vacancies.append(vacancy)

            return manager_vacancies

        except Exception:
            return []

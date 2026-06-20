from datetime import datetime, timedelta

from api_hh.auth_manager import AuthManager
from api_hh.my_types_lib import Manager, Resume, TimeSection, Vacancy
from api_hh.api_hh import VacancyRoute, TokenRoute, ResumeRoute, ManagerRoute
from api_hh.my_types_lib.my_types import LightVacancy
from my_token import access_token, refresh_token

# python -m pytest api_hh/tests/tests.py --log-cli-level=INFO
# python -m pytest api_hh/tests/tests.py -v


class Test:
    manager = Manager(
        id=182334394,
        fio="Юхно Елизавета Геннадьевна",
        access_token=access_token,
        refresh_token=refresh_token,
        expires=0,
        company_id=97839,
        vacancies=[],
    )

    not_manager = Manager(
        id=182334394,
        fio="Юхно Елизавета Геннадьевна",
        access_token="123",
        refresh_token="123",
        expires=0,
        company_id=97839,
        vacancies=[],
    )


class TestManagerRoute(Test):
    def test_ids_real_data(self) -> None:
        """Тест с реальными данными"""

        session = AuthManager(manager=self.manager)
        manager = ManagerRoute(session=session)

        managers_fio: list[str] = [
            "Карчёмова Анастасия Андреевна",
            "Шадрина Наталья Александровна",
            "Валова Кристина Андреевна",
            "Чумакова Марина Евгеньевна",
        ]
        result: list[str] | None = manager.ids(managers_fio=managers_fio)

        assert isinstance(result, list)
        assert len(result) > 0

    def test_ids_unreal_data(self) -> None:
        """Тест с несуществующими данными"""

        session = AuthManager(manager=self.manager)
        manager = ManagerRoute(session=session)

        result: list[str] | None = manager.ids(managers_fio=[])

        assert isinstance(result, list)
        assert len(result) == 0

        result = manager.ids(managers_fio=["123", "123"])

        assert result == []

    def test_ids_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        manager = ManagerRoute(session=session)

        result: list[str] | None = manager.ids(managers_fio=[])

        assert result is None

    def test_ids_wrong_manager(self) -> None:
        """Тест с нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        manager = ManagerRoute(session=session)

        result: list[str] | None = manager.ids(managers_fio=[])

        assert result == []


class TestVacancyRoute(Test):
    def test_get_real_data(self) -> None:
        """Тест с реальными данными"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result_int: Vacancy | None = vacancy.get(vacancy_id=132236231)
        result_str: Vacancy | None = vacancy.get(vacancy_id="132236231")

        assert isinstance(result_int, Vacancy)
        assert isinstance(result_str, Vacancy)

    def test_get_unreal_data(self) -> None:
        """Тест с несуществующими данными"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result_int: Vacancy | None = vacancy.get(vacancy_id=123)
        result_str: Vacancy | None = vacancy.get(vacancy_id="123")

        assert result_int is None
        assert result_str is None

    def test_get_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        vacancy = VacancyRoute(session=session)

        result: Vacancy | None = vacancy.get(vacancy_id="125385878")

        assert result is None

    def test_get_wrong_manager(self) -> None:
        """Тест с нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        vacancy = VacancyRoute(session=session)

        result: Vacancy | None = vacancy.get(vacancy_id="125385878")

        assert result is None

    def test_search_manager(self) -> None:
        """Тест c менеджером"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result: list[str] = vacancy.search(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
            count=12,
        )

        assert isinstance(result, list)
        assert len(result) > 0

    def test_search_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        vacancy = VacancyRoute(session=session)

        result: list[str] = vacancy.search(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
            count=12,
        )

        assert result == []

    def test_search_wrong_manager(self) -> None:
        """Тест с нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        vacancy = VacancyRoute(session=session)

        result: list[str] = vacancy.search(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
            count=12,
        )

        assert result == []

    def test_count_manager(self) -> None:
        """Тест c менеджером"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result: int = vacancy.count(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
        )

        assert isinstance(result, int)
        assert result > 0

    def test_count_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        vacancy = VacancyRoute(session=session)

        result: int = vacancy.count(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
        )

        assert result == 0

    def test_count_wrong_manager(self) -> None:
        """Тест с нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        vacancy = VacancyRoute(session=session)

        result: int = vacancy.count(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
        )

        assert result == 0

    def test_get_page_manager(self) -> None:
        """Тест c менеджером"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result: list[str] = vacancy.get_page(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
            page=0,
        )

        assert isinstance(result, list)
        assert len(result) > 0

    def test_get_page_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        vacancy = VacancyRoute(session=session)

        result: list[str] = vacancy.get_page(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
            page=0,
        )

        assert result == []

    def test_get_page_wrong_manager(self) -> None:
        """Тест с нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        vacancy = VacancyRoute(session=session)

        result: list[str] = vacancy.get_page(
            time_section=TimeSection(
                start_date=datetime.now() - timedelta(days=1), end_date=datetime.now()
            ),
            page=1,
        )

        assert result == []

    def test_get_self_light_manager(self) -> None:
        """Тест c менеджером"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result: list[LightVacancy] | None = vacancy.get_self_light()

        assert isinstance(result, list)

    def test_get_self_light_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        vacancy = VacancyRoute(session=session)

        result: list[LightVacancy] | None = vacancy.get_self_light()

        assert result is None

    def test_get_self_light_wrong_manager(self) -> None:
        """Тест с нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        vacancy = VacancyRoute(session=session)

        result: list[LightVacancy] | None = vacancy.get_self_light()

        assert result == []

    def test_get_self_manager(self) -> None:
        """Тест c менеджером"""

        session = AuthManager(manager=self.manager)
        vacancy = VacancyRoute(session=session)

        result: list[Vacancy | None] | None = vacancy.get_self()

        assert isinstance(result, list)
        assert len(result) > 0

    def test_get_self_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        vacancy = VacancyRoute(session=session)

        result: list[Vacancy | None] | None = vacancy.get_self()

        assert result is None

    def test_get_self_wrong_manager(self) -> None:
        """Тест c нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        vacancy = VacancyRoute(session=session)

        result: list[Vacancy | None] | None = vacancy.get_self()

        assert result == []


class TestResumeRoute(Test):
    vac: list[LightVacancy] | None = VacancyRoute(
        session=AuthManager(manager=Test.manager)
    ).get_self_light()
    if vac:
        full_vac: Vacancy | None = VacancyRoute(
            session=AuthManager(manager=Test.manager)
        ).get(vacancy_id=vac[0].id)

    if not vac:
        vac = []

    def test_search_real_data(self) -> None:
        """Тест c реальными данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)
        vacancy = VacancyRoute(session=session)

        result = None

        if self.vac:
            result_vac: Vacancy | None = vacancy.get(vacancy_id=self.vac[0].id)
            if result_vac:
                result: list[Resume] | None = resume.search(vacancy=result_vac, count=2)

        assert isinstance(result, list)
        assert len(result) > 0

    def test_search_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        resume = ResumeRoute(session=session)
        vacancy = VacancyRoute(session=session)

        result = None

        if self.vac:
            result_vac: Vacancy | None = vacancy.get(vacancy_id=self.vac[0].id)
            if result_vac:
                result: list[Resume] | None = resume.search(vacancy=result_vac)

        assert result is None

    def test_search_wrong_manager(self) -> None:
        """Тест нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        resume = ResumeRoute(session=session)
        vacancy = VacancyRoute(session=session)

        result = None

        if self.vac:
            result_vac: Vacancy | None = vacancy.get(vacancy_id=self.vac[0].id)
            if result_vac:
                result: list[Resume] | None = resume.search(vacancy=result_vac)

        assert result is None

    def test_ids_real_data(self) -> None:
        """Тест c реальными данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)
        vacancy = VacancyRoute(session=session)

        result = None

        if self.vac:
            result_vac: Vacancy | None = vacancy.get(vacancy_id=self.vac[0].id)
            if result_vac:
                result: list[str] | None = resume.ids(vacancy=result_vac, count=2)

        assert isinstance(result, list)
        assert len(result) > 0

    def test_ids_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        resume = ResumeRoute(session=session)
        vacancy = VacancyRoute(session=session)

        result = None

        if self.vac:
            result_vac: Vacancy | None = vacancy.get(vacancy_id=self.vac[0].id)
            if result_vac:
                result: list[str] | None = resume.ids(vacancy=result_vac)

        assert result is None

    def test_ids_wrong_manager(self) -> None:
        """Тест нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        resume = ResumeRoute(session=session)
        vacancy = VacancyRoute(session=session)

        result = None

        if self.vac:
            result_vac: Vacancy | None = vacancy.get(vacancy_id=self.vac[0].id)
            if result_vac:
                result: list[str] | None = resume.ids(vacancy=result_vac)

        assert result is None

    def test_negotiations_real_data(self) -> None:
        """Тест с реальными данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)

        result = None

        if self.vac:
            for i in self.vac:
                id: int = i.id
                result: list[Resume] | None = resume.negotiations(vacancy_id=id)

                if result != []:
                    assert isinstance(result, list)
                    assert len(result) > 0
                    break

        assert isinstance(result, list)
        assert len(result) > 0

    def test_negotiations_unreal_data(self) -> None:
        """Тест с несуществующими данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)

        result: list[Resume] | None = resume.negotiations(vacancy_id=123)

        assert result == []

    def test_negotiations_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        resume = ResumeRoute(session=session)

        result: list[Resume] | None = resume.negotiations(vacancy_id=123)

        assert result is None

    def test_negotiations_wrong_manager(self) -> None:
        """Тест c нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        resume = ResumeRoute(session=session)

        result: list[Resume] | None = resume.negotiations(vacancy_id=123)

        assert result == []

    def test_get_full_real_data(self) -> None:
        """Тест с реальными данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)

        result = None

        if self.full_vac:
            res_id: list[str] | None = resume.ids(vacancy=self.full_vac)
            if res_id:
                result: Resume | None = resume.get_full(resume_id=res_id[0])

        assert isinstance(result, Resume)

    def test_get_full_unreal_data(self) -> None:
        """Тест с несуществующими данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)

        result: Resume | None = resume.get_full(resume_id="aboba")

        assert result is None

    def test_get_full_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        resume = ResumeRoute(session=session)

        result: Resume | None = resume.get_full(resume_id="123")

        assert result is None

    def test_get_full_wrong_manager(self) -> None:
        """Тест c нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        resume = ResumeRoute(session=session)

        result: Resume | None = resume.get_full(resume_id="123")

        assert result is None

    def test_download_real_data(self):
        """Тест c реальными данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)

        res = None

        if self.full_vac:
            res_id: list[str] | None = resume.ids(vacancy=self.full_vac)
            if res_id:
                res: Resume | None = resume.get_full(resume_id=res_id[0])

        result_pdf: bytes | None = None
        result_rtf: bytes | None = None

        if res:
            result_pdf = resume.download(resume_link=res.pdf_link, format="pdf")
            result_rtf = resume.download(resume_link=res.pdf_link, format="rtf")

            assert isinstance(result_pdf, bytes)
            assert isinstance(result_rtf, bytes)

        assert isinstance(result_pdf, bytes)
        assert isinstance(result_rtf, bytes)

    def test_download_unreal_data(self) -> None:
        """Тест с несуществующими данными"""

        session = AuthManager(manager=self.manager)
        resume = ResumeRoute(session=session)

        result_pdf: bytes | None = resume.download(resume_link="123", format="pdf")
        result_rtf: bytes | None = resume.download(resume_link="123", format="rtf")

        assert result_pdf is None
        assert result_rtf is None

    def test_download_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        resume = ResumeRoute(session=session)

        result_pdf: bytes | None = resume.download(resume_link="123", format="pdf")
        result_rtf: bytes | None = resume.download(resume_link="123", format="rtf")

        assert result_pdf is None
        assert result_rtf is None

    def test_download_wrong_manager(self) -> None:
        """Тест нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        resume = ResumeRoute(session=session)

        result_pdf: bytes | None = resume.download(resume_link="123", format="pdf")
        result_rtf: bytes | None = resume.download(resume_link="123", format="rtf")

        assert result_pdf is None
        assert result_rtf is None


class TestTokenRoute(Test):
    def test_count_manager(self) -> None:
        """Тест c менеджером"""

        session = AuthManager(manager=self.manager)
        token = TokenRoute(session=session)

        result: int | None = token.count()

        assert isinstance(result, int)

    def test_count_no_manager(self) -> None:
        """Тест без менеджера"""

        session = AuthManager()
        token = TokenRoute(session=session)

        result: int | None = token.count()

        assert result is None

    def test_count_wrong_manager(self) -> None:
        """Тест c нереальным менеджером"""

        session = AuthManager(manager=self.not_manager)
        token = TokenRoute(session=session)

        result: int | None = token.count()
        assert result is None

from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


class Resume(BaseModel):
    """Тип данных для хранения резюме"""

    id: str
    link: str
    pdf_link: str
    rtf_link: str
    skills: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    personal_info: Optional[str] = None
    last_work: str = ""
    raw: str


class LightVacancy(BaseModel):
    """Базовая вакансия"""

    class Area(BaseModel):
        """Тип данных для хранения расположения вакансии"""

        id: Optional[int] = 0
        name: Optional[str] = ""

    id: int
    name: str
    area: Area
    alternate_url: str
    archived: bool = False

    add_params: dict[str, str | int] = Field(default_factory=dict)

    def apply_params(self, params: dict[str, str | int]) -> "LightVacancy":
        self.add_params.update(params)
        return self


class Vacancy(LightVacancy):
    """Тип данных для хранения вакансии"""

    class Salary(BaseModel):
        """Тип данных для хранения данных о зарплате вакансии"""

        from_: int = 0
        to: int = 0
        currency: str = ""

    class Employer(BaseModel):
        """Тип данных для хранения данных о работадателе вакансии"""

        name: str = ""
        alternate_url: str = ""

    class Coords(BaseModel):
        """Тип данных для хранения координат"""

        lat: float
        lng: float

        def __str__(self) -> str:
            return f"{self.lat} {self.lng}"

    class ProcessedFields(BaseModel):
        """Хранилище полей для обработки"""

        extracted_work_format: str = ""
        extracted_transport: str = ""
        flyout_days_work: str = ""
        transport_model: str = ""
        transport_mark: str = ""
        transport_name: str = ""
        salary_coef: float = 1

    salary: Salary
    type_name: str
    published_at: datetime
    employer: Employer
    schedule_name: str
    professional_roles_name: list[str]
    experience_name: str
    employment_name: str
    work_format: list[str]
    working_hours: list[str]
    work_schedule_by_days: list[str]
    description: str
    skills: list[str]
    create_time: datetime
    work_coords: Optional[Coords]
    need_flyout: bool = False

    raw: str
    processed_fields: ProcessedFields = ProcessedFields()


class Manager(BaseModel):
    """Тип данных для хранения менеджера"""

    id: int
    fio: str
    access_token: str
    refresh_token: str
    expires: int
    company_id: int
    business_unit: Optional[str] = None
    vacancies: list[Vacancy] = Field(default_factory=list)


class SmartDate:
    """Тип данных для хранения времени с быстрым возвратом в iso формате

    Returns:
        str: Время в iso формате
    """

    date: datetime

    def __init__(self, date: datetime) -> None:
        self.date = date.replace(microsecond=0)

    def __str__(self) -> str:
        return self.date.isoformat()

    def timestamp(self) -> float:
        return self.date.timestamp()


class TimeSection:
    """Тип данных для хранения промежутков времени

    Returns:
        str: Время в формате (start_date, end_date)
    """

    start_date: SmartDate
    end_date: SmartDate

    def __init__(self, start_date: datetime, end_date: datetime) -> None:
        if start_date > end_date:
            raise Exception("Неверно задан временной промежуток")

        self.start_date = SmartDate(date=start_date)
        self.end_date = SmartDate(date=end_date)

    def __str__(self) -> str:
        return f"({self.start_date.date}, {self.end_date.date})"

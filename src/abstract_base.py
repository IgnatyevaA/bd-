"""
Абстрактные интерфейсы для соблюдения принципов SOLID (Open/Closed, DIP).
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class AbstractAPIClient(ABC):
    """Интерфейс клиента внешнего API (HeadHunter)."""

    @abstractmethod
    def get_employers(self, employer_ids: List[str]) -> List[Dict[str, Any]]:
        """Получить данные о работодателях по списку ID."""

    @abstractmethod
    def get_vacancies(self, employer_id: str) -> List[Dict[str, Any]]:
        """Получить список вакансий по ID работодателя."""

    @abstractmethod
    def get_all_vacancies_for_employers(self, employer_ids: List[str]) -> List[Dict[str, Any]]:
        """Получить все вакансии для списка работодателей."""


class AbstractDBController(ABC):
    """Интерфейс контроля БД (создание БД и таблиц, вставка данных)."""

    @abstractmethod
    def create_database(self, db_name: str) -> None:
        """Создать БД, если она не существует."""

    @abstractmethod
    def create_tables(self) -> None:
        """Создать необходимые таблицы."""

    @abstractmethod
    def insert_data(self, table_name: str, data: List[Dict[str, Any]]) -> None:
        """Вставить список словарей в указанную таблицу."""


class AbstractDBManager(ABC):
    """Интерфейс работы с данными (чтение/аналитика)."""

    @abstractmethod
    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """Список компаний и количество вакансий у каждой."""

    @abstractmethod
    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """Все вакансии с названием компании, вакансии, зарплатой и ссылкой."""

    @abstractmethod
    def get_avg_salary(self) -> float:
        """Средняя зарплата по всем вакансиям."""

    @abstractmethod
    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """Вакансии с зарплатой выше средней."""

    @abstractmethod
    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """Вакансии по ключевому слову в названии (LIKE)."""



"""
Модуль для работы с API HeadHunter.
"""

import requests
import time
from typing import List, Dict, Any
from .abstract_base import AbstractAPIClient


class HHAPIClient(AbstractAPIClient):
    """Клиент для работы с API HeadHunter."""

    def __init__(self):
        """Инициализация клиента API."""
        self.base_url = "https://api.hh.ru"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def get_employers(self, employer_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Получить данные о работодателях.

        Args:
            employer_ids: Список ID работодателей

        Returns:
            Список данных о работодателях
        """
        employers = []
        for employer_id in employer_ids:
            try:
                url = f"{self.base_url}/employers/{employer_id}"
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                employers.append(response.json())
                time.sleep(0.25)  # Соблюдение лимитов API
            except requests.RequestException as e:
                print(f"Ошибка при получении данных работодателя {employer_id}: {e}")
                continue
        return employers

    def get_vacancies(self, employer_id: str) -> List[Dict[str, Any]]:
        """
        Получить вакансии работодателя.

        Args:
            employer_id: ID работодателя

        Returns:
            Список вакансий
        """
        vacancies = []
        page = 0
        per_page = 100

        while True:
            try:
                url = f"{self.base_url}/vacancies"
                params = {
                    'employer_id': employer_id,
                    'page': page,
                    'per_page': per_page,
                    'only_with_salary': True,
                    'locale': 'RU',
                    'salary_currency': 'RUR'
                }
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()

                if not data.get('items'):
                    break

                vacancies.extend(data['items'])

                if page >= data.get('pages', 1) - 1:
                    break

                page += 1
                time.sleep(0.25)  # Соблюдение лимитов API

            except requests.RequestException as e:
                print(f"Ошибка при получении вакансий работодателя {employer_id}: {e}")
                break

        return vacancies

    def get_all_vacancies_for_employers(self, employer_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Получить все вакансии для списка работодателей.

        Args:
            employer_ids: Список ID работодателей

        Returns:
            Список всех вакансий
        """
        all_vacancies = []
        for employer_id in employer_ids:
            print(f"Получение вакансий для работодателя {employer_id}...")
            vacancies = self.get_vacancies(employer_id)
            all_vacancies.extend(vacancies)
            print(f"Получено {len(vacancies)} вакансий")
        return all_vacancies

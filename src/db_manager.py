"""
Модуль для работы с данными в базе данных PostgreSQL.
"""

import psycopg2
from configparser import ConfigParser
from typing import List, Dict, Any
from .abstract_base import AbstractDBManager


class DBManager(AbstractDBManager):
    """Менеджер для работы с данными в базе данных."""

    def __init__(self, config_file: str = "config/database.ini") -> None:
        """
        Инициализация менеджера базы данных.

        Args:
            config_file: Путь к файлу конфигурации
        """
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, str]:
        """
        Загрузить конфигурацию из файла.

        Returns:
            Словарь с параметрами подключения
        """
        config = ConfigParser()
        config.read(self.config_file)
        return {
            'host': config.get('postgresql', 'host'),
            'database': config.get('postgresql', 'database'),
            'user': config.get('postgresql', 'user'),
            'password': config.get('postgresql', 'password'),
            'port': config.get('postgresql', 'port')
        }

    def _get_connection(self) -> psycopg2.extensions.connection:
        """
        Получить подключение к базе данных.

        Returns:
            Подключение к базе данных
        """
        return psycopg2.connect(**self.config)  # type: ignore

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """
        Получить список всех компаний и количество вакансий у каждой компании.

        Returns:
            Список компаний с количеством вакансий
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT e.name, COUNT(v.id) as vacancies_count
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.employer_id, e.name
                ORDER BY vacancies_count DESC
            """)

            results = []
            for row in cursor.fetchall():
                results.append({
                    'company_name': row[0],
                    'vacancies_count': row[1]
                })

            cursor.close()
            conn.close()
            return results

        except psycopg2.Error as e:
            print(f"Ошибка при получении списка компаний: {e}")
            return []

    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """
        Получить список всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию.

        Returns:
            Список вакансий с деталями
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT e.name as company_name, v.name as vacancy_name,
                       v.salary_from, v.salary_to, v.salary_currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                ORDER BY e.name, v.name
            """)

            results = []
            for row in cursor.fetchall():
                salary_info = ""
                if row[2] or row[3]:
                    if row[2] and row[3]:
                        salary_info = f"{row[2]} - {row[3]} {row[4] or ''}"
                    elif row[2]:
                        salary_info = f"от {row[2]} {row[4] or ''}"
                    elif row[3]:
                        salary_info = f"до {row[3]} {row[4] or ''}"
                else:
                    salary_info = "Не указана"

                results.append({
                    'company_name': row[0],
                    'vacancy_name': row[1],
                    'salary': salary_info,
                    'url': row[5]
                })

            cursor.close()
            conn.close()
            return results

        except psycopg2.Error as e:
            print(f"Ошибка при получении списка вакансий: {e}")
            return []

    def get_avg_salary(self) -> float:
        """
        Получить среднюю зарплату по вакансиям.

        Returns:
            Средняя зарплата
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT AVG(
                    CASE
                        WHEN salary_from IS NOT NULL AND salary_to IS NOT NULL
                        THEN (salary_from + salary_to) / 2
                        WHEN salary_from IS NOT NULL
                        THEN salary_from
                        WHEN salary_to IS NOT NULL
                        THEN salary_to
                        ELSE NULL
                    END
                ) as avg_salary
                FROM vacancies
                WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
            """)

            result = cursor.fetchone()
            avg_salary = result[0] if result and result[0] else 0.0

            cursor.close()
            conn.close()
            return round(avg_salary, 2)

        except psycopg2.Error as e:
            print(f"Ошибка при получении средней зарплаты: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Получить список всех вакансий, у которых зарплата выше средней по всем вакансиям.

        Returns:
            Список вакансий с зарплатой выше средней
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                WITH avg_salary AS (
                    SELECT AVG(
                        CASE
                            WHEN salary_from IS NOT NULL AND salary_to IS NOT NULL
                            THEN (salary_from + salary_to) / 2
                            WHEN salary_from IS NOT NULL
                            THEN salary_from
                            WHEN salary_to IS NOT NULL
                            THEN salary_to
                            ELSE NULL
                        END
                    ) as avg_sal
                    FROM vacancies
                    WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
                )
                SELECT e.name as company_name, v.name as vacancy_name,
                       v.salary_from, v.salary_to, v.salary_currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                CROSS JOIN avg_salary
                WHERE (
                    CASE
                        WHEN v.salary_from IS NOT NULL AND v.salary_to IS NOT NULL
                        THEN (v.salary_from + v.salary_to) / 2
                        WHEN v.salary_from IS NOT NULL
                        THEN v.salary_from
                        WHEN v.salary_to IS NOT NULL
                        THEN v.salary_to
                        ELSE NULL
                    END
                ) > avg_salary.avg_sal
                ORDER BY (
                    CASE
                        WHEN v.salary_from IS NOT NULL AND v.salary_to IS NOT NULL
                        THEN (v.salary_from + v.salary_to) / 2
                        WHEN v.salary_from IS NOT NULL
                        THEN v.salary_from
                        WHEN v.salary_to IS NOT NULL
                        THEN v.salary_to
                        ELSE 0
                    END
                ) DESC
            """)

            results = []
            for row in cursor.fetchall():
                salary_info = ""
                if row[2] or row[3]:
                    if row[2] and row[3]:
                        salary_info = f"{row[2]} - {row[3]} {row[4] or ''}"
                    elif row[2]:
                        salary_info = f"от {row[2]} {row[4] or ''}"
                    elif row[3]:
                        salary_info = f"до {row[3]} {row[4] or ''}"

                results.append({
                    'company_name': row[0],
                    'vacancy_name': row[1],
                    'salary': salary_info,
                    'url': row[5]
                })

            cursor.close()
            conn.close()
            return results

        except psycopg2.Error as e:
            print(f"Ошибка при получении вакансий с высокой зарплатой: {e}")
            return []

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Получить список всех вакансий, в названии которых содержатся переданные слова.

        Args:
            keyword: Ключевое слово для поиска

        Returns:
            Список вакансий, содержащих ключевое слово
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT e.name as company_name, v.name as vacancy_name,
                       v.salary_from, v.salary_to, v.salary_currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE LOWER(v.name) LIKE LOWER(%s)
                ORDER BY e.name, v.name
            """, (f'%{keyword}%',))

            results = []
            for row in cursor.fetchall():
                salary_info = ""
                if row[2] or row[3]:
                    if row[2] and row[3]:
                        salary_info = f"{row[2]} - {row[3]} {row[4] or ''}"
                    elif row[2]:
                        salary_info = f"от {row[2]} {row[4] or ''}"
                    elif row[3]:
                        salary_info = f"до {row[3]} {row[4] or ''}"
                else:
                    salary_info = "Не указана"

                results.append({
                    'company_name': row[0],
                    'vacancy_name': row[1],
                    'salary': salary_info,
                    'url': row[5]
                })

            cursor.close()
            conn.close()
            return results

        except psycopg2.Error as e:
            print(f"Ошибка при поиске вакансий по ключевому слову: {e}")
            return []

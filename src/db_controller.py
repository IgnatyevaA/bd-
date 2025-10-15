"""
Модуль для управления базой данных PostgreSQL.
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from configparser import ConfigParser
from typing import List, Dict, Any, Optional
from .abstract_base import AbstractDBController


class DatabaseController(AbstractDBController):
    """Контроллер для работы с базой данных PostgreSQL."""

    def __init__(self, config_file: str = "config/database.ini"):
        """
        Инициализация контроллера базы данных.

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

    def _get_connection(self, database: Optional[str] = None) -> psycopg2.extensions.connection:
        """
        Получить подключение к базе данных.

        Args:
            database: Имя базы данных (если не указано, используется из конфигурации)

        Returns:
            Подключение к базе данных
        """
        db_config = self.config.copy()
        if database:
            db_config['database'] = database
        return psycopg2.connect(**db_config)  # type: ignore

    def create_database(self, db_name: str) -> None:
        """
        Создать базу данных.

        Args:
            db_name: Имя базы данных
        """
        try:
            # Подключаемся к базе postgres для создания новой БД
            conn = self._get_connection('postgres')
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()

            # Проверяем, существует ли база данных
            cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
            exists = cursor.fetchone()

            if not exists:
                cursor.execute(f"CREATE DATABASE {db_name}")
                print(f"База данных {db_name} создана успешно")
            else:
                print(f"База данных {db_name} уже существует")

            cursor.close()
            conn.close()

        except psycopg2.Error as e:
            print(f"Ошибка при создании базы данных: {e}")

    def create_tables(self) -> None:
        """Создать таблицы в базе данных."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Создание таблицы работодателей
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    id SERIAL PRIMARY KEY,
                    employer_id INTEGER UNIQUE NOT NULL,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(500),
                    description TEXT,
                    area VARCHAR(100),
                    open_vacancies INTEGER DEFAULT 0
                )
            """)

            # Создание таблицы вакансий
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    id SERIAL PRIMARY KEY,
                    vacancy_id INTEGER UNIQUE NOT NULL,
                    employer_id INTEGER REFERENCES employers(employer_id) ON DELETE CASCADE,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(500),
                    salary_from INTEGER,
                    salary_to INTEGER,
                    salary_currency VARCHAR(10),
                    area VARCHAR(100),
                    published_at TIMESTAMP,
                    requirement TEXT,
                    responsibility TEXT
                )
            """)

            conn.commit()
            cursor.close()
            conn.close()
            print("Таблицы созданы успешно")

        except psycopg2.Error as e:
            print(f"Ошибка при создании таблиц: {e}")

    def insert_data(self, table_name: str, data: List[Dict[str, Any]]) -> None:
        """
        Вставить данные в таблицу.

        Args:
            table_name: Имя таблицы
            data: Список данных для вставки
        """
        if not data:
            return

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if table_name == 'employers':
                self._insert_employers(cursor, data)
            elif table_name == 'vacancies':
                self._insert_vacancies(cursor, data)

            conn.commit()
            cursor.close()
            conn.close()
            print(f"Данные вставлены в таблицу {table_name}: {len(data)} записей")

        except psycopg2.Error as e:
            print(f"Ошибка при вставке данных в таблицу {table_name}: {e}")

    def _insert_employers(self, cursor: psycopg2.extensions.cursor,
                          employers: List[Dict[str, Any]]) -> None:
        """Вставить данные работодателей."""
        for employer in employers:
            cursor.execute("""
                INSERT INTO employers (employer_id, name, url, description, area, open_vacancies)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (employer_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    description = EXCLUDED.description,
                    area = EXCLUDED.area,
                    open_vacancies = EXCLUDED.open_vacancies
            """, (
                employer.get('id'),
                employer.get('name', ''),
                employer.get('site_url', ''),
                employer.get('description', ''),
                employer.get('area', {}).get('name', '') if employer.get('area') else '',
                employer.get('open_vacancies', 0)
            ))

    def _insert_vacancies(self, cursor: psycopg2.extensions.cursor,
                          vacancies: List[Dict[str, Any]]) -> None:
        """Вставить данные вакансий."""
        for vacancy in vacancies:
            salary = vacancy.get('salary')
            salary_from = salary.get('from') if salary else None
            salary_to = salary.get('to') if salary else None
            salary_currency = salary.get('currency') if salary else None

            cursor.execute("""
                INSERT INTO vacancies (
                    vacancy_id, employer_id, name, url, salary_from, salary_to,
                    salary_currency, area, published_at, requirement, responsibility
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    salary_from = EXCLUDED.salary_from,
                    salary_to = EXCLUDED.salary_to,
                    salary_currency = EXCLUDED.salary_currency,
                    area = EXCLUDED.area,
                    published_at = EXCLUDED.published_at,
                    requirement = EXCLUDED.requirement,
                    responsibility = EXCLUDED.responsibility
            """, (
                vacancy.get('id'),
                vacancy.get('employer', {}).get('id'),
                vacancy.get('name', ''),
                vacancy.get('alternate_url', ''),
                salary_from,
                salary_to,
                salary_currency,
                (vacancy.get('area', {}).get('name', '')
                 if vacancy.get('area') else ''),
                vacancy.get('published_at'),
                vacancy.get('snippet', {}).get('requirement', '') if vacancy.get('snippet') else '',
                (vacancy.get('snippet', {}).get('responsibility', '')
                 if vacancy.get('snippet') else '')
            ))

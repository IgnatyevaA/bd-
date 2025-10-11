import psycopg2
from .Config import Config
from .Utils import Utils

class DBControllerEmployers:

    """Класс для сохранения работодателей в базу данных"""

    def __init__(self, path_file: str = 'data/file_workers.json'):
        """Инициализация подключения к базе данных"""
        self.conn = psycopg2.connect(**Config.config())
        self.cur = self.conn.cursor()
        self.path_file = path_file

    def _create_table(self) -> None:

        """Создание таблицы работодателей"""

        try:
            with self.conn:
                self.cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS employers (
                        emp_id SERIAL PRIMARY KEY,
                        name_employer VARCHAR(100) NOT NULL UNIQUE
                    )
                    """
                )
        except Exception as e:
            print(f"Ошибка при создании таблицы: {e}")

    def save(self) -> None:

        """Сохранение работодателей в базу данных"""

        self.emps = Utils._uniq(self.path_file)
        self._create_table()
        try:
            with self.conn:
                for emp in self.emps:
                    self.cur.execute("INSERT INTO employers (name_employer) VALUES (%s)", (emp,))
                self.conn.commit()
            print("Работодатели сохранены")
        except Exception as e:
            print(f"Ошибка при сохранении работодателей: {e}")
        finally:
            if self.cur:
                self.cur.close()
            if self.conn:
                self.conn.close()


class DBControllerVacancies:

    """Класс для сохранения вакансий в базу данных"""

    def __init__(self, path_file: str = 'data/file_workers.json'):
        """Инициализация подключения к базе данных"""
        self.conn = psycopg2.connect(**Config.config())
        self.cur = self.conn.cursor()
        self.path_file = path_file
        self.vacancies = Utils.reader_file(path_file)

    def _create_table(self) -> None:

        """Создание таблицы вакансий"""

        try:
            with self.conn:
                self.cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS vacancies (
                        vacancy_id VARCHAR(30) PRIMARY KEY,
                        emp_id INTEGER REFERENCES employers(emp_id),
                        title VARCHAR(100) NOT NULL,
                        description TEXT,
                        salary_from INTEGER,
                        salary_to INTEGER,
                        currency VARCHAR(3),
                        url VARCHAR(150)
                    )
                    """
                )
        except Exception as e:
            print(f"Ошибка при создании таблицы: {e}")

    def save(self) -> None:

        """Сохранение вакансий в базу данных"""

        self._create_table()
        try:
            with self.conn:
                for vacancy in self.vacancies:
                    self.cur.execute(
                        "SELECT emp_id FROM employers WHERE name_employer = %s",
                        (vacancy.get("employer"),)
                    )
                    result = self.cur.fetchone()
                    if result:
                        emp_id = result[0]
                        salary = vacancy.get("salary", {})
                        self.cur.execute(
                            """
                            INSERT INTO vacancies (
                                vacancy_id,
                                emp_id,
                                title,
                                description,
                                salary_from,
                                salary_to,
                                currency,
                                url
                            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            (
                                vacancy.get("id"),
                                emp_id,
                                vacancy.get("name"),
                                vacancy.get("description"),
                                salary.get("from"),
                                salary.get("to"),
                                salary.get("currency"),
                                vacancy.get("url"),
                            ),
                        )
                self.conn.commit()
            print("Вакансии сохранены")
        except Exception as e:
            print(f"Ошибка при сохранении вакансий: {e}")
        finally:
            if self.cur:
                self.cur.close()
            if self.conn:
                self.conn.close()

"""
Основной модуль для работы с вакансиями HeadHunter.
"""

import sys
import os

# Добавляем путь к модулям
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.hh_api import HHAPIClient  # noqa: E402
from src.db_controller import DatabaseController  # noqa: E402
from src.db_manager import DBManager  # noqa: E402
from src.user_interface import UserInterface  # noqa: E402
from src.utils import get_employer_ids, validate_database_config  # noqa: E402


def create_database_and_tables():
    """Создать базу данных и таблицы."""
    print("Создание базы данных и таблиц...")

    db_controller = DatabaseController()

    # Создаем базу данных
    db_controller.create_database("hh_vacancies")

    # Создаем таблицы
    db_controller.create_tables()

    print("База данных и таблицы созданы успешно!")


def load_data_from_api():
    """Загрузить данные с API HeadHunter."""
    print("Загрузка данных с API HeadHunter...")

    # Инициализация компонентов
    api_client = HHAPIClient()
    db_controller = DatabaseController()

    # Получаем ID работодателей
    employer_ids = get_employer_ids()
    print(f"Получение данных для {len(employer_ids)} работодателей...")

    # Получаем данные о работодателях
    print("Получение данных о работодателях...")
    employers = api_client.get_employers(employer_ids)

    # Сохраняем данные о работодателях
    db_controller.insert_data('employers', employers)

    # Получаем вакансии
    print("Получение вакансий...")
    all_vacancies = api_client.get_all_vacancies_for_employers(employer_ids)

    # Сохраняем вакансии
    db_controller.insert_data('vacancies', all_vacancies)

    print("Данные загружены успешно!")
    print(f"Работодателей: {len(employers)}")
    print(f"Вакансий: {len(all_vacancies)}")


def run_user_interface():
    """Запустить интерфейс пользователя."""
    print("Запуск интерфейса пользователя...")

    db_manager = DBManager()
    user_interface = UserInterface(db_manager)
    user_interface.run()


def main():
    """Главная функция программы."""
    try:
        print("Запуск программы работы с вакансиями HeadHunter")
        print("=" * 50)

        # Проверяем конфигурацию базы данных
        db_controller = DatabaseController()
        if not validate_database_config(db_controller.config):
            print("Ошибка в конфигурации базы данных!")
            print("Проверьте файл config/database.ini")
            return

        # Создаем базу данных и таблицы
        create_database_and_tables()

        # Загружаем данные с API
        load_data_from_api()

        # Запускаем интерфейс пользователя
        run_user_interface()

    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем")
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
        print("Проверьте настройки подключения к базе данных и интернет-соединение")


if __name__ == "__main__":
    main()

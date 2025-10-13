"""
Модуль для взаимодействия с пользователем.
"""

from .db_manager import DBManager


class UserInterface:
    """Интерфейс для взаимодействия с пользователем."""

    def __init__(self, db_manager: DBManager):
        """
        Инициализация интерфейса.

        Args:
            db_manager: Менеджер базы данных
        """
        self.db_manager = db_manager

    def show_companies_and_vacancies_count(self) -> None:
        """Показать список компаний и количество вакансий."""
        companies = self.db_manager.get_companies_and_vacancies_count()
        print("\nКомпании и количество вакансий:")
        print("-" * 50)
        for company in companies:
            print(f"{company['company_name']}: {company['vacancies_count']} вакансий")

    def show_all_vacancies(self) -> None:
        """Показать все вакансии."""
        vacancies = self.db_manager.get_all_vacancies()
        print("\nВсе вакансии:")
        print("-" * 80)
        if not vacancies:
            print("Вакансии не найдены")
            return

        for vacancy in vacancies:
            print(f"Компания: {vacancy['company_name']}")
            print(f"Вакансия: {vacancy['vacancy_name']}")
            print(f"Зарплата: {vacancy['salary']}")
            print(f"Ссылка: {vacancy['url']}")
            print("-" * 40)

    def show_avg_salary(self) -> None:
        """Показать среднюю зарплату."""
        avg_salary = self.db_manager.get_avg_salary()
        print(f"\nСредняя зарплата по всем вакансиям: {avg_salary:,.2f} руб.")

    def show_vacancies_with_higher_salary(self) -> None:
        """Показать вакансии с зарплатой выше средней."""
        vacancies = self.db_manager.get_vacancies_with_higher_salary()
        print("\nВакансии с зарплатой выше средней:")
        print("-" * 80)
        if not vacancies:
            print("Вакансии не найдены")
            return

        for vacancy in vacancies:
            print(f"Компания: {vacancy['company_name']}")
            print(f"Вакансия: {vacancy['vacancy_name']}")
            print(f"Зарплата: {vacancy['salary']}")
            print(f"Ссылка: {vacancy['url']}")
            print("-" * 40)

    def show_vacancies_with_keyword(self) -> None:
        """Показать вакансии по ключевому слову."""
        keyword = input("\nВведите ключевое слово для поиска: ").strip()
        if not keyword:
            print("Ключевое слово не может быть пустым")
            return

        vacancies = self.db_manager.get_vacancies_with_keyword(keyword)
        print(f"\nВакансии с ключевым словом '{keyword}':")
        print("-" * 80)
        if not vacancies:
            print("Вакансии не найдены")
            return

        for vacancy in vacancies:
            print(f"Компания: {vacancy['company_name']}")
            print(f"Вакансия: {vacancy['vacancy_name']}")
            print(f"Зарплата: {vacancy['salary']}")
            print(f"Ссылка: {vacancy['url']}")
            print("-" * 40)

    def show_menu(self) -> None:
        """Показать главное меню."""
        print("\n" + "=" * 60)
        print("СИСТЕМА УПРАВЛЕНИЯ ВАКАНСИЯМИ HEADHUNTER")
        print("=" * 60)
        print("1. Показать список компаний и количество вакансий")
        print("2. Показать все вакансии")
        print("3. Показать среднюю зарплату по вакансиям")
        print("4. Показать вакансии с зарплатой выше средней")
        print("5. Найти вакансии по ключевому слову")
        print("0. Выход")
        print("=" * 60)

    def run(self) -> None:
        """Запустить интерфейс пользователя."""
        while True:
            self.show_menu()
            choice = input("\nВыберите действие (0-5): ").strip()

            if choice == "0":
                print("\nДо свидания!")
                break
            elif choice == "1":
                self.show_companies_and_vacancies_count()
            elif choice == "2":
                self.show_all_vacancies()
            elif choice == "3":
                self.show_avg_salary()
            elif choice == "4":
                self.show_vacancies_with_higher_salary()
            elif choice == "5":
                self.show_vacancies_with_keyword()
            else:
                print("Неверный выбор. Попробуйте снова.")

            input("\nНажмите Enter для продолжения...")

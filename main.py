from src.HhApi import HhApi
from src.DBcontoller import DBControllerEmployers, DBControllerVacancies
from src.DBmanager import DBManager


def main():
    # Главная функция программы
    print("Запуск программы...")
    
    # Пытаемся загрузить данные
    try:
        # Сначала парсим вакансии с сайта
        parse_vacancies() 
        # Потом сохраняем их в базу данных
        get_vacancies()
        print("Данные успешно загружены!")
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        return  # Выходим из программы если что-то пошло не так

    # Основной цикл программы
    while True: 
        # Показываем пользователю меню
        print("\n" + "="*50)
        print("МЕНЮ ПРОГРАММЫ")
        print("="*50)
        print("1. Показать все компании и сколько у них вакансий")
        print("2. Показать все вакансии с зарплатами")
        print("3. Показать среднюю зарплату")
        print("4. Показать вакансии с зарплатой выше средней")
        print("5. Найти вакансии по слову")
        print("6. Выйти")
        print("="*50)

        # Получаем выбор пользователя
        choice = input("Введите номер действия: ")

        # Обрабатываем выбор
        try:
            if choice == "1":
                # Показываем компании
                print("\nКомпании и количество вакансий:")
                companies = DBManager().get_companies_and_vacancies_count()
                if companies:
                    for company in companies:
                        print(f"- {company['название компании']}: {company['количество вакансий']} вакансий")
                else:
                    print("Нет данных о компаниях")
            elif choice == "2":
                # Показываем все вакансии
                print("\nВсе вакансии:")
                vacancies = DBManager().get_all_vacancies()
                if vacancies:
                    for vacancy in vacancies:
                        salary_info = f"{vacancy['зарплата от']}-{vacancy['зарплата до']}" if vacancy['зарплата до'] else f"от {vacancy['зарплата от']}"
                        print(f"- {vacancy['название компании']}: {vacancy['название вакансии']} ({salary_info} руб.) - {vacancy['url']}")
                else:
                    print("Нет данных о вакансиях")
            elif choice == "3":
                # Показываем среднюю зарплату
                print("\nСредняя зарплата:")
                avg_salary = DBManager().get_avg_salary()
                print(f"Средняя зарплата: {avg_salary} рублей")
            elif choice == "4":
                # Показываем вакансии с высокой зарплатой
                print("\nВакансии с зарплатой выше средней:")
                high_salary_vacancies = DBManager().get_vacancies_with_higher_salary()
                if high_salary_vacancies:
                    for vacancy in high_salary_vacancies:
                        print(f"- {vacancy['название компании']}: {vacancy['название вакансии']} ({vacancy['зарплата от']} руб.) - {vacancy['url']}")
                else:
                    print("Нет вакансий с зарплатой выше средней")
            elif choice == "5":
                # Поиск по ключевому слову
                keyword = input("Введите слово для поиска: ")
                print(f"\nРезультаты поиска по слову '{keyword}':")
                search_results = DBManager().get_vacancies_with_keyword(keyword)
                if search_results:
                    for result in search_results:
                        print(f"- {result['company']}: {result['vacancy']} ({result['salary']} руб.) - {result['url']}")
                else:
                    print("Ничего не найдено")
            elif choice == "6":
                # Выход из программы
                print("До свидания!")
                break
            else:
                print("Неправильный выбор! Попробуйте еще раз.")
        except Exception as e:
            print(f"Произошла ошибка: {e}")


def saver(saver):
    # Функция для сохранения данных
    # Принимает объект для сохранения и вызывает его метод save()
    saver.save()


def get_vacancies():
    # Функция для получения и сохранения вакансий в базу данных
    print("Начинаем сохранение данных в базу...")
    
    # Создаем объекты для сохранения работодателей и вакансий
    saver_employers = DBControllerEmployers()
    saver_vacancies = DBControllerVacancies()
    
    # Собираем их в список
    savers = [saver_employers, saver_vacancies]
    
    # Проходим по списку и сохраняем данные
    for saver in savers:
        print(f"Сохраняем {type(saver).__name__}...")
        saver.save()
    
    print("Сохранение завершено!")


def parse_vacancies():
    # Функция для парсинга вакансий с сайта HeadHunter
    print("Начинаем парсинг вакансий с HeadHunter...")
    
    # Создаем объект для работы с API
    parser = HhApi('data/file_workers.json')
    
    # Загружаем вакансии
    parser.load_vacancies()
    
    print("Парсинг завершен!")


if __name__ == "__main__":
    main()
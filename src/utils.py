"""
Утилиты для работы с проектом.
"""

from typing import List, Dict


def get_employer_ids() -> List[str]:
    """
    Получить список ID интересных работодателей.

    Returns:
        Список ID работодателей
    """
    return [
        "1057",     # Сбербанк
        "3529",     # Яндекс
        "1740",     # ВКонтакте
        "15478",    # VK
        "78638",    # Тинькофф
        "2180",     # Ozon
        "1122462",  # СберТех
        "1455",     # Mail.ru Group
        "2748",     # Ростелеком
        "87021",    # МТС
        "3776",     # Мегафон
        "41862",    # Авито
        "84585",    # 2ГИС
        "1102540",  # Райффайзенбанк
        "1272486"   # Альфа-Банк
    ]


def validate_database_config(config: Dict[str, str]) -> bool:
    """
    Проверить корректность конфигурации базы данных.

    Args:
        config: Конфигурация базы данных

    Returns:
        True если конфигурация корректна, False иначе
    """
    required_fields = ['host', 'database', 'user', 'password', 'port']
    for field in required_fields:
        if not config.get(field):
            print(f"Отсутствует обязательное поле: {field}")
            return False
    return True

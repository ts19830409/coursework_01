import json
import logging
from datetime import datetime

from src.log_helper import create_file_handler
from src.utils import times
from src.views import get_events_page_data, get_main_page_data

logger = logging.getLogger("main")
logger.setLevel(logging.INFO)
file_handler = create_file_handler("main.log")
file_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
logger.addHandler(file_handler)


def web_page() -> None:
    times_of_day = times()
    print(f"{times_of_day}, пользователь!")
    print(
        """
                 Выберите необходимый пункт меню:
                 1 - Данные для страницы 'Главная'
                 2 - Данные для страницы 'События'"""
    )
    print()
    while True:
        while True:
            number = input("Введите число 1 или 2: ").strip()
            if number.isdigit():
                choice = int(number)
                break
            else:
                print("Введите число '1' или '2'")

        if choice == 1:
            print("Будет произведена выгрузка данных для страницы 'Главная'")
            print()
            print("Введите дату и время в формате 'YYYY-MM-DD HH:MM:SS'")
            while True:
                user_date = input().strip()

                try:
                    datetime.strptime(user_date, "%Y-%m-%d %H:%M:%S")
                    print("Подождите, идет сбор данных...")
                    break
                except ValueError:
                    print("Неверный формат! Пример: 2024-01-15 14:30:00")

            main_json = get_main_page_data(user_date)

            json_str = json.dumps(main_json, indent=2, ensure_ascii=False, default=str)
            print(json_str)
            break

        elif choice == 2:
            print("Будет произведена выгрузка данных для страницы 'События'")
            print("Введите дату в формате 'YYYY-MM-DD'")
            while True:
                user_date = input().strip()
                try:
                    datetime.strptime(user_date, "%Y-%m-%d")
                    break
                except ValueError:
                    print("Неверный формат! Пример: 2024-01-15")

            print(
                """Выберите необходимый период:
            1 - неделя, на которую приходится введенная дата;
            2 - месяц, на который приходится введенная дата;
            3 - год, на который приходится введенная дата;
            4 - все данные до указанной дата
            * при не заполненном поле будет выбран период 'месяц';
            """
            )
            while True:
                user_period = input().strip()
                if user_period in ("1", "2", "3", "4") or user_period == "":
                    if user_period == "1":
                        period = "W"
                    elif user_period == "2" or user_period == "":
                        period = "M"
                    elif user_period == "3":
                        period = "Y"
                    else:
                        period = "ALL"
                    break
                else:
                    print("Введите число от 1 до 4 или нажать Enter")

            print("Подождите, идет сбор данных...")
            event_json = get_events_page_data(user_date, period)
            json_str = json.dumps(event_json, indent=2, ensure_ascii=False, default=str)
            print(json_str)
            break

        else:
            print("Введите число '1' или '2'")


if __name__ == "__main__":
    logger.info("Программа запущена")
    web_page()
    logger.info("Программа завершена")

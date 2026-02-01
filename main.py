import json
import logging
import sys
from datetime import datetime
from typing import Optional

import pandas as pd

from src.log_helper import create_file_handler
from src.reports import (
    filter_last_3_months,
    main_report_function,
    spending_by_category,
    spending_by_weekday,
    spending_by_workday,
)
from src.services import (
    find_person_transfers,
    find_phone_transactions,
    increased_cashback,
    main_service_function,
    simple_search,
)
from src.utils import times
from src.views import get_events_page_data, get_main_page_data

logger = logging.getLogger("main")
logger.setLevel(logging.INFO)
file_handler = create_file_handler("main.log")
file_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
logger.addHandler(file_handler)


def correct_numbers(text: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
    """Вспомогательная функция для чисел"""
    while True:
        user_input = input(text).strip()
        if user_input.isdigit():
            page_num = int(user_input)

            if min_val is not None and max_val is not None:
                if min_val <= page_num <= max_val:
                    return page_num
                else:
                    print(f"Введите число от {min_val} до {max_val}")

        else:
            print(f"{user_input} не является числом")


def correct_date(text: str) -> str:
    """Вспомогательная функция для дат"""
    while True:
        user_date = input(text).strip()
        try:
            datetime.strptime(user_date, "%Y-%m-%d")
            return user_date
        except ValueError:
            print("Неверный формат! Пример: 2024-01-15")


def df_report_page() -> pd.DataFrame:
    """Вспомогательная функция для отчетов"""
    date = correct_date("Введите дату в формате 'YYYY-MM-DD': ")
    df = main_report_function()
    df_report = filter_last_3_months(df, date)
    return df_report


def main_page() -> None:
    """Функция главного меню"""
    logger.info("Программа запущена")
    times_of_day = times()
    print("=" * 43)
    print("Приложение для анализа банковских операций")
    print("=" * 43)
    print("-" * 23)
    print("Главное меню программы")
    print("-" * 23)
    print(f"{times_of_day}, Уважаемый пользователь!")
    print(
        """
       Выберите категорию:
       1 - Веб-страницы
       2 - Сервисы
       3 - Отчеты
       4 - Выход
     """
    )

    main_choice = correct_numbers("Введите число от 1 до 4: ", 1, 4)

    if main_choice == 1:
        logger.info('Выбрано меню "Вэб-страницы"')
        print('Меню "Вэб-страницы"')
        web_page()
    elif main_choice == 2:
        logger.info('Выбрано меню "Сервисы"')
        print('Меню "Сервисы"')
        services_page()
    elif main_choice == 3:
        logger.info('Выбрано меню "Отчеты"')
        print('Меню "Отчеты"')
        report_page()
    else:
        logger.info("Завершение работы программы")
        sys.exit(0)


def web_page() -> None:
    """Функция меню Вэб-страницы"""
    while True:
        print(
            """
            Выберите необходимый пункт меню:
            1 - Данные для страницы 'Главная'
            2 - Данные для страницы 'События'
            3 - Назад
        """
        )

        web_choice = correct_numbers("Введите число от 1 до 3: ", 1, 3)

        if web_choice == 1:
            logger.info('Выбран пункт для страницы "Главная"')
            print("Будет произведена выгрузка данных для страницы 'Главная'")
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
            logger.info("Данные сформированы")
            print(json_str)
            print("Данные сформированы")

        elif web_choice == 2:
            print("Будет произведена выгрузка данных для страницы 'События'")
            logger.info('Выбран пункт для страницы "События"')
            web_date = correct_date("Введите дату в формате 'YYYY-MM-DD': ")

            print(
                """
                Выберите необходимый период:
                1 - неделя, на которую приходится введенная дата;
                2 - месяц, на который приходится введенная дата;
                3 - год, на который приходится введенная дата;
                4 - все данные до указанной дата
                * при не заполненном поле будет выбран период 'месяц';
                """
            )

            period_map = {"": "M", "1": "W", "2": "M", "3": "Y", "4": "ALL"}
            inp_user = input('Введите число от 1 до 4 или нажмите "Enter": ').strip()

            while inp_user not in period_map:
                print("Повторите ввод согласно подсказке")
                inp_user = input().strip()
            period_choice = period_map[inp_user]

            print("Подождите, идет сбор данных...")
            event_json = get_events_page_data(web_date, period_choice)
            json_str = json.dumps(event_json, indent=2, ensure_ascii=False, default=str)
            logger.info("Данные сформированы")
            print(json_str)
            print("Данные сформированы")

        else:
            logger.info("Возврат в главное меню")
            main_page()
            break


def services_page() -> None:
    """Функция меню Сервисов"""
    while True:
        print(
            """
            Выберите необходимый пункт меню:
            1 - Выгодные категории повышенного кешбэка
            2 - Поиск по ключевому слову
            3 - Поиск по телефонным номерам
            4 - Поиск переводов физическим лицам
            5 - Назад
        """
        )
        services_choice = correct_numbers("Введите число от 1 до 5: ", 1, 5)
        df_services = main_service_function()

        if services_choice == 1:
            logger.info("Выбран пункт для категории повышенного кешбэка")
            print("Анализ категорий повышенного кэшбека")
            user_year = correct_numbers("Введите год, за который проводится анализ в формате 'YYYY: ", 2010, 2026)
            user_month = correct_numbers("Введите месяц, за который проводится анализ (число от 1 до 12) : ", 1, 12)

            best_cashback = increased_cashback(df_services, user_year, user_month)
            logger.info("Данные сформированы")
            print("Данные сформированы")
            print(best_cashback)

        elif services_choice == 2:
            print("Поиск по ключевому слову")
            logger.info("Выбран пункт поиска по ключевому слову")
            while True:
                search_text = input("Введите ключевое слово: ")
                if search_text == "":
                    print("Строка поиска не может быть пустой")
                else:
                    break

            search = simple_search(df_services, search_text)
            logger.info("Данные сформированы")
            print("Данные сформированы")
            print(search)

        elif services_choice == 3:
            print("Поиск по телефонным номерам")
            logger.info("Выбран пункт поиска по телефонным номерам")
            find_phone = find_phone_transactions(df_services)
            logger.info("Данные сформированы")
            print("Данные сформированы")
            print(find_phone)

        elif services_choice == 4:
            print("Переводы физическим лицам")
            logger.info("Выбран пункт переводов физическим лицам")
            find_person = find_person_transfers(df_services)
            logger.info("Данные сформированы")
            print("Данные сформированы")
            print(find_person)

        else:
            logger.info("Возврат в главное меню")
            main_page()
            break


def report_page() -> None:
    """Функция меню Отчетов"""
    while True:
        print(
            """
            Выберите необходимый пункт меню:
            1 - Траты по категории
            2 - Траты по дням недели
            3 - Траты в рабочий/выходной день
            4 - Назад
        """
        )

        report_choice = correct_numbers("Введите число от 1 до 4: ", 1, 4)

        if report_choice == 1:
            print("Траты по категории")
            logger.info("Выбран пункт трат по категории")
            df_report = df_report_page()

            while True:
                category_text = input("Введите категорию: ")
                if category_text == "":
                    print("Категория не может быть пустой")
                else:
                    break

            by_category = spending_by_category(df_report, category_text)
            logger.info("Данные сформированы и сохранены в файл")
            print("Данные сформированы и сохранены в файл")
            print(by_category.to_string(index=False))

        elif report_choice == 2:
            print("Траты по дням недели")
            logger.info("Выбран пункт трат по дням недели")
            df_report = df_report_page()

            by_weekday = spending_by_weekday(df_report)
            logger.info("Данные сформированы и сохранены в файл")
            print("Данные сформированы и сохранены в файл")
            print(by_weekday.to_string(index=False))

        elif report_choice == 3:
            print("Траты в рабочий/выходной день")
            logger.info("Выбран пункт трат в рабочий/выходной день")
            df_report = df_report_page()

            by_workday = spending_by_workday(df_report)
            logger.info("Данные сформированы и сохранены в файл")
            print("Данные сформированы и сохранены в файл")
            print(by_workday.to_string(index=False))

        else:
            logger.info("Возврат в главное меню")
            main_page()
            break


if __name__ == "__main__":
    # logger.info("Программа запущена")
    main_page()
    # web_page()
    # logger.info("Программа завершена")

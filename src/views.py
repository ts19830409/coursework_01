"""Модуль для основных функций страниц 'Главная' и 'События'"""

import logging

from .log_helper import create_file_handler
from .utils import (
    exchange_rate,
    expenses_by_category,
    filter_of_date_event,
    filter_of_date_main,
    get_user_settings,
    receipts,
    stock_price,
    times,
    top_and_other_expenses,
    top_transactions,
    total_expenses,
    total_expenses_cashback,
)

logger = logging.getLogger("views")
logger.setLevel(logging.DEBUG)
file_handler = create_file_handler("views.log")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def get_main_page_data(datetime_str: str) -> dict:
    """Главная функция для страницы 'Главная'"""
    logger.info("Формируем данные для страницы 'Главная'")

    # 1. Приветствие
    # now = datetime.datetime.now()
    greeting = times()

    # 2. Фильтруем данные
    df_filtered = filter_of_date_main(datetime_str)

    # 3. Карты и кешбэк
    cards_data = total_expenses_cashback(df_filtered)

    # 4. Топ транзакций
    top_data = top_transactions(df_filtered)

    # 5. Курсы валют и акции
    settings = get_user_settings()
    currency_data = exchange_rate(settings)
    stock_data = stock_price(settings)

    main_result = {
        "greeting": greeting,
        "cards": cards_data["cards"],
        "top_transactions": top_data["top_transactions"],
        "currency_rates": currency_data,
        "stock_prices": stock_data,
    }

    logger.info("Данные сформированы")

    return main_result


def get_events_page_data(date_str: str, period: str = "M") -> dict:
    """Главная функция для страницы 'События'"""

    logger.info("Формируем данные для страницы 'События'")
    # 1. Доходы
    df_income = filter_of_date_event(date_str, period, "income")
    income_data = receipts(df_income)

    # 2. Расходы
    df_expenses = filter_of_date_event(date_str, period, "expenses")
    total_exp = total_expenses(df_expenses)

    # 3. Категории расходов
    expenses_by_cat = expenses_by_category(df_expenses)

    # 4. Топ-7 + остальное + переводы
    df_top, other_sum, df_cash = top_and_other_expenses(expenses_by_cat)
    main_list = df_top.to_dict("records")
    if other_sum > 0:
        main_list.append({"category": "Остальное", "amount": other_sum})

    # 5. Курсы валют и акции
    settings = get_user_settings()
    currency_data = exchange_rate(settings)
    stock_data = stock_price(settings)

    logger.info("Данные сформированы")
    return {
        "expenses": {"total_amount": total_exp, "main": main_list, "transfers_and_cash": df_cash.to_dict("records")},
        "income": income_data,
        "currency_rates": currency_data,
        "stock_prices": stock_data,
    }

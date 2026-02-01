"""Модуль функций для 'Сервисов'"""

import logging

import pandas as pd

from .log_helper import create_file_handler
from .utils import get_clean_data

logger = logging.getLogger("services")
logger.setLevel(logging.DEBUG)
file_handler = create_file_handler("services.log")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def main_service_function() -> pd.DataFrame:
    """Функция подготовки DataFrame для сервисов"""
    raw_service_df = get_clean_data()
    df_service = raw_service_df.copy()
    df_service = df_service.drop(columns=["Номер карты"])
    df_service = df_service[(df_service["Статус"] == "OK") & (df_service["Сумма платежа"] < 0)]

    return df_service


def increased_cashback(df_service: pd.DataFrame, year: int, month: int) -> dict:
    """Функция определения повышенного кешбэка"""
    df_filter = df_service.copy()
    df_filter["Дата операции"] = pd.to_datetime(
        df_filter["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce"
    )

    logger.info("Начат сбор данных для анализа категорий повышенного кешбэка")
    mask = (df_filter["Дата операции"].dt.year == year) & (df_filter["Дата операции"].dt.month == month)
    filter_cashback_df = df_filter[mask]

    if filter_cashback_df.empty:
        logger.info("Нет данных")
        return {}

    exclude_categories = ["Переводы", "Наличные"]
    filter_cashback_df = filter_cashback_df[~filter_cashback_df["Категория"].isin(exclude_categories)]

    if filter_cashback_df.empty:
        logger.info("Нет данных")
        return {}

    sum_category_cashback = (
        filter_cashback_df.groupby("Категория")["Сумма платежа"].sum().abs().sort_values(ascending=False)
    )
    top_cashback = (sum_category_cashback * 0.01).round().astype(int).head(3)

    logger.info("Ответ сформирован")
    return top_cashback.to_dict()  # type: ignore


def simple_search(df_service: pd.DataFrame, text_request: str) -> dict:
    """Функция поиска по ключевому слову"""

    logger.info("Начат сбор данных по ключевому слову")
    mask = df_service["Описание"].str.contains(text_request, case=False, na=False) | df_service[
        "Категория"
    ].str.contains(text_request, case=False, na=False)

    if not mask.any():
        logger.info("По ключевому слову ничего данных нет")
        return {}

    search = df_service[mask]

    logger.info("Ответ сформирован")
    return {"found_transactions": search.to_dict("records")}


def find_phone_transactions(df_service: pd.DataFrame) -> dict:
    """Функция поиска транзакций по телефонным номерам"""

    logger.info("Начат сбор данных по телефонным номерам")
    phone_pattern = r"\+7\s?\d{3}\s?\d{3}[\s-]?\d{2}[\s-]?\d{2}"
    mask = df_service["Описание"].str.contains(phone_pattern, na=False)

    if not mask.any():
        logger.info("Телефонные номера не найдены")
        return {}

    phone_transactions = df_service[mask]
    logger.info("Ответ сформирован")
    return {"phone_transactions": phone_transactions.to_dict("records")}


def find_person_transfers(df_service: pd.DataFrame) -> dict:
    """Функция поиска переводов физическим лицам"""

    logger.info("Начат сбор данных переводов физическим лицам")
    name_pattern = r"\b[А-ЯЁ][а-яё]+\s[А-ЯЁ]\."

    mask = (df_service["Категория"] == "Переводы") & (df_service["Описание"].str.contains(name_pattern, na=False))

    if not mask.any():
        logger.info("Переводы физическим лицам не найдены")
        return {}

    person_transfers = df_service[mask]
    logger.info("Ответ сформирован")
    return {"person_transfers": person_transfers.to_dict("records")}


# if __name__ == "__main__":
# 	#a = get_clean_data()
# 	b = main_service_function()
# 	print(b)
# 	print()
# 	cash = increased_cashback(b, 2019, 4)
# 	print(cash)
# 	print()
# 	search_text = 'аптека'
# 	requests = simple_search(b, search_text)
# 	print(requests)
# 	print()
# 	tel =  find_phone_transactions(b)
# 	print(tel)
# 	print()
# 	person = find_person_transfers(b)
# 	print(person)

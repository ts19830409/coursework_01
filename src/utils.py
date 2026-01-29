"""
Модуль для вспомогательных функций страниц 'Главная' и 'События'
"""

import datetime
import json
import logging
import os
from functools import lru_cache

import pandas as pd
import requests
from dotenv import load_dotenv

from .log_helper import create_file_handler

logger = logging.getLogger("utils")
logger.setLevel(logging.DEBUG)
file_handler = create_file_handler("utils.log")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

"""
Общие функции для страниц 'Главная' и 'События'
"""


@lru_cache(maxsize=1)
def get_data_from_excel() -> pd.DataFrame:
    """Функция чтения xlsx-файла"""
    load_dotenv()
    xlsx_file = os.getenv("EXCEL_PATH")

    if xlsx_file is None:
        logger.error("EXCEL_PATH не задан в .env файле")
        raise ValueError("EXCEL_PATH не задан в .env файле")

    logger.info("Начало чтения excel-файла")
    if os.path.exists(xlsx_file) and os.path.getsize(xlsx_file) > 0:
        try:
            df_data_excel = pd.read_excel(xlsx_file)  # читаем excel файл
            logger.info("Excel-файл прочитан")
        except Exception as e:
            logger.error(f"Ошибка чтения excel-файла: {e}")
            raise RuntimeError(f"Ошибка чтения excel-файла {xlsx_file}: {e}")

        required_columns = ["Дата операции", "Номер карты", "Статус", "Сумма платежа", "Категория", "Описание"]
        logger.debug("Подготавливаются данные для DataFrame на основе excel-файла")
        not_col = []
        for columns in required_columns:
            if columns not in df_data_excel.columns:
                not_col.append(columns)

        if not_col:
            logger.error(f"Отсутствуют колонки: {not_col}")
            raise KeyError(f"Отсутствуют колонки: {not_col}")
        else:
            basic_df = df_data_excel[required_columns]  # основной Data Frame
            logger.info(f"DataFrame создан. Записей: {len(basic_df)}")
        return basic_df
    else:
        if not os.path.exists(xlsx_file):
            logger.error("Excel-файл не найден")
            raise FileNotFoundError(f"Excel-файл не найден {xlsx_file}")
        else:
            logger.error("Excel-файл пуст")
            raise ValueError(f"Excel-файл пуст {xlsx_file}")


def get_clean_data() -> pd.DataFrame:
    """Функция заполняющая пустые поля на прочерки (----)"""
    raw_df = get_data_from_excel()
    df_of_file = raw_df.copy()
    text_columns = ["Номер карты", "Категория"]
    for col in text_columns:
        if col in df_of_file.columns:
            df_of_file[col] = df_of_file[col].fillna("----")
    return df_of_file


def get_user_settings() -> dict:
    """Функция загрузки JSON-файла пользовательских настроек"""
    load_dotenv()
    json_file = os.getenv("JSON_PATH")

    if json_file is None:
        raise ValueError("JSON_PATH не задан в .env файле")
    logger.info("Начало загрузки JSON-файла")
    if os.path.exists(json_file) and os.path.getsize(json_file) > 0:
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                settings = json.load(f)
                logger.debug("Загружаем JSON-файл")
                if not isinstance(settings, dict):
                    logger.error("Данные в JSON-файле не являются словарем")
                    return {}
            logger.info(f"JSON-файл успешно загружен: {len(settings)} элементов")
            return settings

        except json.JSONDecodeError:
            logger.error("Ошибка формата JSON в файле")
            return {}
    else:
        if not os.path.exists(json_file):
            logger.error("JSON-файл не найден")
        else:
            logger.error("JSON-файл пустой")
        return {}


def exchange_rate(settings: dict) -> list:
    """Функция для определения курса валют"""
    load_dotenv()
    api_key = os.getenv("API_KEY")

    if not api_key:
        raise ValueError("API_KEY не задан в .env файле")

    if "user_currencies" not in settings:
        logger.error("В настройках отсутствует ключ 'user_currencies'")
        raise KeyError("В настройках отсутствует ключ 'user_currencies'")

    currencies = settings["user_currencies"]
    if not currencies:
        logger.warning("Список акций пуст")
        return []

    currency_list = []

    logger.debug("Подключение к 'https://api.twelvedata.com' для получения курса валют")
    connection = False
    for currency in settings["user_currencies"]:
        symbol = f"{currency}/RUB"
        url = f"https://api.twelvedata.com/currency_conversion?symbol={symbol}&apikey={api_key}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            if not connection:
                logger.info("Подключение установлено")
                connection = True

            logger.info(f"Курс по {currency} получен")
            data = response.json()
            rate = float(data["rate"])
            currency_list.append({"currency": currency, "rate": round(rate, 2)})
        else:
            logger.error(f"Ошибка подключения, код {response.status_code}")

    logger.info("Данные обработаны")
    return currency_list


def stock_price(settings: dict) -> list:
    """Функция определения курса акций"""
    load_dotenv()
    api_key = os.getenv("API_KEY")

    if not api_key:
        raise ValueError("API_KEY не задан в .env файле")

    if "user_stocks" not in settings:
        logger.error("В настройках отсутствует ключ 'user_stocks'")
        raise KeyError("В настройках отсутствует ключ 'user_stocks'")

    stocks = settings["user_stocks"]
    if not stocks:
        logger.warning("Список акций пуст")
        return []

    stock_list = []

    logger.debug("Подключение к 'https://api.twelvedata.com' для получения курса акций")
    connection = False
    for stock in settings["user_stocks"]:
        url = f"https://api.twelvedata.com/price?symbol={stock}&apikey={api_key}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            if not connection:
                logger.info("Подключение установлено")
                connection = True
            logger.info(f"Курс по {stock} получен")
            data = response.json()
            price = float(data["price"])
            stock_list.append({"stock": stock, "price": round(price, 2)})
        else:
            logger.error(f"Ошибка подключения, код {response.status_code}")

    logger.info("Данные обработаны")
    return stock_list


"""
Страница 'Главная'
"""


def times() -> str:
    """Функция определения времени суток"""
    now = datetime.datetime.now()

    if 6 <= now.hour < 12:
        return "Доброе утро"
    elif 12 <= now.hour < 18:
        return "Добрый день"
    elif 18 <= now.hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def filter_of_date_main(user_date: str) -> pd.DataFrame:
    """Функция фильтрации диапазона дат по введенной дате для страницы 'Главная'"""
    end_date = pd.to_datetime(user_date)
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0)
    df = get_clean_data()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
    mask = (
        (df["Дата операции"] >= start_date)
        & (df["Дата операции"] <= end_date)
        & (df["Статус"] == "OK")
        & (df["Сумма платежа"] < 0)
    )
    df_of_period_main = df[mask].copy()
    return df_of_period_main


def total_expenses_cashback(df_of_period_main: pd.DataFrame) -> dict:
    """Функция подсчета общей суммы расходов и кэшбэка по каждой карте"""
    total_sum = df_of_period_main.groupby("Номер карты")["Сумма платежа"].sum().abs()
    df_total_sum = pd.DataFrame(
        {
            "last_digits": total_sum.index.str.replace("*", ""),
            "total_spent": total_sum.values,
            "cashback": (total_sum.values * 0.01).round(2),  # type: ignore
        }
    )

    return {"cards": df_total_sum.to_dict(orient="records")}


def top_transactions(df_of_period_main: pd.DataFrame, n: int = 5) -> dict:
    """Функция для определения топ-5 транзакций"""
    df_top = df_of_period_main.copy()
    df_top["_abs"] = df_top["Сумма платежа"].abs()
    df_top = df_top.sort_values("_abs", ascending=False).head(n)
    df_top = pd.DataFrame(
        {
            "date": df_top["Дата операции"].dt.strftime("%d.%m.%Y"),
            "amount": df_top["Сумма платежа"].abs().round(2),  # без минуса для красоты
            "category": df_top["Категория"],
            "description": df_top["Описание"],
        }
    ).reset_index(drop=True)

    return {"top_transactions": df_top.to_dict(orient="records")}


"""
Страница 'Событие'
"""


def filter_of_date_event(user_date: str, time_period: str = "M", transaction_type: str = "expenses") -> pd.DataFrame:
    """Функция фильтрации диапазона дат по введенной дате для страницы 'События'"""
    end_date = pd.to_datetime(user_date)

    if time_period == "W":
        start_date = end_date - pd.Timedelta(days=end_date.weekday())
        start_date = start_date.replace(hour=0, minute=0, second=0)
    elif time_period == "M":
        start_date = end_date.replace(day=1, hour=0, minute=0, second=0)
    elif time_period == "Y":
        start_date = end_date.replace(month=1, day=1, hour=0, minute=0, second=0)
    elif time_period == "ALL":
        start_date = pd.Timestamp.min
    else:
        raise ValueError(f"Неизвестный период: {time_period}")

    df = get_clean_data()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")

    mask = (df["Дата операции"] >= start_date) & (df["Дата операции"] <= end_date) & (df["Статус"] == "OK")

    if transaction_type == "expenses":
        mask = mask & (df["Сумма платежа"] < 0)
    elif transaction_type == "income":
        mask = mask & (df["Сумма платежа"] > 0)

    df_of_period_event = df[mask].copy()
    return df_of_period_event


def total_expenses(df_of_period_event: pd.DataFrame) -> int:
    """Функция подсчета общих расходов за период"""
    all_sum = int(round(df_of_period_event["Сумма платежа"].abs().sum()))
    return all_sum


def expenses_by_category(df_of_period_event: pd.DataFrame) -> pd.DataFrame:
    """Функция сортировки общей суммы для каждой категории"""
    sum_category = df_of_period_event.groupby("Категория")["Сумма платежа"].sum().abs().sort_values(ascending=False)
    df_sum_category = pd.DataFrame({"category": sum_category.index, "amount": sum_category.values.round().astype(int)})  # type: ignore
    return df_sum_category


def top_and_other_expenses(
    df_expenses_by_category: pd.DataFrame, n: int = 5
) -> tuple[pd.DataFrame, int, pd.DataFrame]:
    """Функция определения ТОП-7 затратных категорий,
    общей суммы остальных расходов,
    создания нового DataFrame по категориям 'Наличные' и 'Переводы'"""

    df_cash_transfers = df_expenses_by_category[df_expenses_by_category["category"].isin(["Наличные", "Переводы"])]

    df_other_category = df_expenses_by_category[~df_expenses_by_category["category"].isin(["Наличные", "Переводы"])]

    df_top_expenses = df_other_category.head(n).reset_index(drop=True)

    if len(df_other_category) >= n:
        other_sum = df_other_category["amount"].iloc[n:].sum()
    else:
        other_sum = 0

    return df_top_expenses, int(other_sum), df_cash_transfers


def receipts(df_income: pd.DataFrame) -> dict:
    """Функция расчета прихода"""

    total_amount = int(round(df_income["Сумма платежа"].sum()))
    grouped = (
        df_income.groupby("Категория")["Сумма платежа"]
        .sum()
        .sort_values(ascending=False)
        .round()
        .astype(int)
        .reset_index()
    )

    grouped.columns = ["category", "amount"]

    return {"total_amount": total_amount, "main": grouped.to_dict("records")}

"""Модуль функций для 'Отчетов'"""

import json
import logging
import os
from datetime import datetime, timedelta
from typing import Any, Callable, Optional, TypeVar, cast
from functools import lru_cache
import pandas as pd

from .log_helper import create_file_handler
from .utils import get_clean_data

logger = logging.getLogger("reports")
logger.setLevel(logging.DEBUG)
file_handler = create_file_handler("reports.log")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

F = TypeVar("F", bound=Callable[..., pd.DataFrame])


def report_to_file(filename: Optional[str] = None) -> Callable[[F], F]:  # filename=None значит "необязательный"
    """Декоратор сохранения отчета в JSON-файл"""

    def decorator(func: F) -> F:
        def wrapper(*args: Any, **kwargs: Any) -> pd.DataFrame:
            result = func(*args, **kwargs)

            file_to_save = filename or f"{func.__name__}.json"

            os.makedirs("reports", exist_ok=True)
            filepath = f"reports/{file_to_save}"
            logger.info("Начало сохранения JSON файла")
            try:
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(result.to_dict("records"), f, ensure_ascii=False, indent=2)
                    logger.debug("JSON-файл сохранен")
            except Exception:
                logger.error("Ошибка сохранения JSON-файла")

            return result

        return cast(F, wrapper)

    return decorator

@lru_cache(maxsize=1)
def main_report_function() -> pd.DataFrame:
    """Функция подготовки DataFrame для отчетов"""
    raw_report_df = get_clean_data()
    df_report = raw_report_df.copy()
    df_report = df_report[(df_report["Статус"] == "OK") & (df_report["Сумма платежа"] < 0)]

    return df_report


def filter_last_3_months(df_report: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """Функция фильтрует DataFrame за последние 3 месяца"""
    df_report["Дата операции"] = pd.to_datetime(
        df_report["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce"
    )
    if date is None:
        end_date = datetime.now()
    else:
        end_date = datetime.strptime(date, "%Y-%m-%d")

    start_date = end_date - timedelta(days=90)

    mask = (df_report["Дата операции"] >= start_date) & (df_report["Дата операции"] <= end_date)
    df_report_date = df_report[mask]
    return df_report_date


@report_to_file()
def spending_by_category(df_report_date: pd.DataFrame, category: str) -> pd.DataFrame:
    """Функция для фильтрации расходов по категории"""

    logger.info("Начат сбор данных для фильтрации расходов по категории")
    df_category = df_report_date[df_report_date["Категория"] == category]

    if df_category.empty:
        logger.info("Нет данных")
        return pd.DataFrame(columns=["Категория", "Сумма"])

    sum_category = df_category["Сумма платежа"].abs().sum().round(2)

    df_report_sum_category = pd.DataFrame({"Категория": [category], "Сумма": [sum_category]})
    logger.info("Ответ сформирован")
    return df_report_sum_category


@report_to_file()
def spending_by_weekday(df_report_date: pd.DataFrame) -> pd.DataFrame:
    """Функция определения средних расходов по дням недели"""

    df_by_weekday = df_report_date.copy()

    logger.info("Начат сбор данных для определения средних расходов по дням недели")
    df_by_weekday["День недели номер"] = df_by_weekday["Дата операции"].dt.dayofweek

    if df_by_weekday.empty:
        logger.info("Нет данных")
        return pd.DataFrame(columns=["День недели", "Средняя сумма"])

    days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
    df_by_weekday["День недели"] = df_by_weekday["День недели номер"].apply(lambda x: days[x])

    df_by_average_weekday = (
        df_by_weekday.groupby(["День недели номер", "День недели"])["Сумма платежа"]
        .apply(lambda x: x.abs().mean().round(2))  # type: ignore
        .reset_index()
    )

    df_by_average_weekday = df_by_average_weekday.sort_values("День недели номер")
    df_by_average_weekday = df_by_average_weekday[["День недели", "Сумма платежа"]]
    df_by_average_weekday.columns = ["День недели", "Средняя сумма"]

    logger.info("Ответ сформирован")
    return df_by_average_weekday


@report_to_file()
def spending_by_workday(df_report_date: pd.DataFrame) -> pd.DataFrame:
    """Функция определения расходов в рабочий/выходной день"""

    df_by_workday = df_report_date.copy()

    logger.info("Начат сбор данных для определения расходов в рабочий/выходной день")
    df_by_workday["День недели номер"] = df_by_workday["Дата операции"].dt.dayofweek
    df_by_workday["Тип дня"] = df_by_workday["День недели номер"].apply(
        lambda day_num: "Рабочий день" if day_num < 5 else "Выходной день"
    )

    if df_by_workday.empty:
        logger.info("Нет данных")
        return pd.DataFrame(columns=["Тип дня", "Средняя сумма"])

    df_by_average_workday = (
        df_by_workday.groupby("Тип дня")["Сумма платежа"].apply(lambda x: x.abs().mean().round(2)).reset_index()  # type: ignore
    )

    df_by_average_workday.columns = ["Тип дня", "Средняя сумма"]
    logger.info("Ответ сформирован")
    return df_by_average_workday


# if __name__ == "__main__":
#     df = main_report_function()
#     df_last_3_months = filter_last_3_months(df, date="2021-11-16")
#     report_1 = spending_by_category(df_last_3_months, "Супермаркеты")
#     print(report_1.to_string(index=False))
#     print()
#     report_2 = spending_by_weekday(df_last_3_months)
#     print(report_2.to_string(index=False))
#     print()
#     report_3 = spending_by_workday(df_last_3_months)
#     print(report_3.to_string(index=False))

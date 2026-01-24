"""Модуль для основных функций страниц 'Главная' и 'События'"""

import json
import datetime
from utils import (times, filter_of_date_main, total_expenses_cashback, top_transactions,
                   read_user_json, exchange_rate, stock_price,
                   filter_of_date_event, total_expenses, expenses_by_category,
                   top_and_other_expenses ,receipts)


def get_main_page_data(datetime_str: str) -> dict:
	"""Главная функция для страницы 'Главная'"""
	# 1. Приветствие
	now = datetime.datetime.now()
	greeting = times(now.hour)
	
	# 2. Фильтруем данные
	df_filtered = filter_of_date_main(datetime_str)
	
	# 3. Карты и кешбэк
	cards_data = total_expenses_cashback(df_filtered)
	
	# 4. Топ транзакций
	top_data = top_transactions(df_filtered)
	
	# 5. Курсы валют и акции
	settings = read_user_json()
	currency_data = exchange_rate(settings)
	stock_data = stock_price(settings)
	
	return {
		"greeting": greeting,
		"cards": cards_data["cards"],
		"top_transactions": top_data["top_transactions"],
		"currency_rates": currency_data,
		"stock_prices": stock_data
	}


def get_events_page_data(date_str: str, period: str = 'M') -> dict:
	"""Главная функция для страницы 'События'"""
	# 1. Доходы
	df_income = filter_of_date_event(date_str, period, 'income')
	income_data = receipts(df_income)
	
	# 2. Расходы
	df_expenses = filter_of_date_event(date_str, period, 'expenses')
	total_exp = total_expenses(df_expenses)
	
	# 3. Категории расходов
	expenses_by_cat = expenses_by_category(df_expenses)
	
	# 4. Топ-7 + остальное + переводы
	df_top, other_sum, df_cash = top_and_other_expenses(expenses_by_cat)
	
	# 5. Курсы валют и акции
	settings = read_user_json()
	currency_data = exchange_rate(settings)
	stock_data = stock_price(settings)
	
	return {
		"expenses": {
			"total_amount": total_exp,
			"main": {
				"categories": df_top.to_dict('records'),
				"other": other_sum
			},
			"transfers_and_cash": df_cash.to_dict('records')
		},
		"income": income_data,
		"currency_rates": currency_data,
		"stock_prices": stock_data
	}

if __name__ == "__main__":
	test_date = "2021-12-02 12:05:58"
	result = get_events_page_data(test_date)
	
	# 1. Выводим весь JSON красиво
	json_str = json.dumps(
		result,
		indent=2,
		ensure_ascii=False,  # чтобы русский текст нормально отображался
		default=str  # на случай, если есть datetime объекты
	)
	print(json_str)
	
	

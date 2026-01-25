"""
Тесты для модуля views.py
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
import datetime
import sys
import json

# Добавляем путь к src для импорта
#sys.path.append('src')

# Импортируем функции из views.py
from src.views import get_main_page_data, get_events_page_data


# Фикстуры для тестов
@pytest.fixture
def mock_datetime():
	"""Фикстура для мока datetime"""
	with patch('src.views.datetime.datetime') as mock_dt:
		mock_now = Mock()
		mock_now.hour = 12
		mock_dt.now.return_value = mock_now
		yield mock_dt


@pytest.fixture
def sample_filtered_df():
	"""Фикстура для отфильтрованных данных"""
	return pd.DataFrame({
		'Номер карты': ['**1234', '**5678'],
		'Сумма платежа': [-1000, -2000],
		'Дата операции': pd.to_datetime(['2023-12-01', '2023-12-15']),
		'Категория': ['Еда', 'Транспорт'],
		'Описание': ['Ресторан', 'Такси'],
		'Статус': ['OK', 'OK']
	})


@pytest.fixture
def mock_settings():
	"""Фикстура для настроек"""
	return {
		'user_currencies': ['USD', 'EUR'],
		'user_stocks': ['AAPL', 'GOOGL']
	}


# Тесты для функции get_main_page_data
class TestGetMainPageData:
	"""Тесты для функции get_main_page_data"""
	
	@patch('src.views.times')
	@patch('src.views.filter_of_date_main')
	@patch('src.views.total_expenses_cashback')
	@patch('src.views.top_transactions')
	@patch('src.views.read_user_json')
	@patch('src.views.exchange_rate')
	@patch('src.views.stock_price')
	def test_get_main_page_data_success(
			self, mock_stock, mock_exchange, mock_read_json,
			mock_top, mock_cashback, mock_filter, mock_times, mock_datetime
	):
		"""Тест успешного выполнения get_main_page_data"""
		# Настраиваем моки
		mock_times.return_value = "Добрый день"
		mock_filter.return_value = pd.DataFrame({'test': [1, 2]})
		
		mock_cashback.return_value = {
			"cards": [
				{"last_digits": "1234", "total_spent": 1000, "cashback": 10},
				{"last_digits": "5678", "total_spent": 2000, "cashback": 20}
			]
		}
		
		mock_top.return_value = {
			"top_transactions": [
				{"date": "01.12.2023", "amount": 1000, "category": "Еда", "description": "Ресторан"}
			]
		}
		
		mock_read_json.return_value = {
			'user_currencies': ['USD'],
			'user_stocks': ['AAPL']
		}
		
		mock_exchange.return_value = [{'currency': 'USD', 'rate': 75.5}]
		mock_stock.return_value = [{'stock': 'AAPL', 'price': 150.25}]
		
		# Вызываем функцию
		result = get_main_page_data('2023-12-31')
		
		# Проверяем структуру результата
		assert isinstance(result, dict)
		assert 'greeting' in result
		assert 'cards' in result
		assert 'top_transactions' in result
		assert 'currency_rates' in result
		assert 'stock_prices' in result
		
		# Проверяем значения
		assert result['greeting'] == "Добрый день"
		assert len(result['cards']) == 2
		assert len(result['top_transactions']) == 1
		assert len(result['currency_rates']) == 1
		assert len(result['stock_prices']) == 1
		
		# Проверяем вызовы функций
		mock_times.assert_called_once_with(12)
		mock_filter.assert_called_once_with('2023-12-31')
		mock_cashback.assert_called_once()
		mock_top.assert_called_once()
		mock_read_json.assert_called_once()
		mock_exchange.assert_called_once()
		mock_stock.assert_called_once()
	
	@patch('src.views.times')
	@patch('src.views.filter_of_date_main')
	@patch('src.views.read_user_json')
	def test_get_main_page_data_empty_filter(
			self, mock_read_json, mock_filter, mock_times, mock_datetime
	):
		"""Тест с пустыми отфильтрованными данными"""
		# Настраиваем моки
		mock_times.return_value = "Добрый день"
		mock_filter.return_value = pd.DataFrame()  # Пустой DataFrame
		mock_read_json.return_value = {'user_currencies': [], 'user_stocks': []}
		
		# Мокаем остальные функции
		with patch('src.views.total_expenses_cashback') as mock_cashback, \
				patch('src.views.top_transactions') as mock_top, \
				patch('src.views.exchange_rate') as mock_exchange, \
				patch('src.views.stock_price') as mock_stock:
			mock_cashback.return_value = {"cards": []}
			mock_top.return_value = {"top_transactions": []}
			mock_exchange.return_value = []
			mock_stock.return_value = []
			
			# Вызываем функцию
			result = get_main_page_data('2023-12-31')
			
			# Проверяем что функция не падает
			assert isinstance(result, dict)
			assert result['greeting'] == "Добрый день"
			assert result['cards'] == []
			assert result['top_transactions'] == []
	
	@patch('src.views.times')
	@patch('src.views.filter_of_date_main')
	@patch('src.views.read_user_json')
	def test_get_main_page_data_exception_handling(
			self, mock_read_json, mock_filter, mock_times, mock_datetime
	):
		"""Тест обработки исключений"""
		mock_times.return_value = "Добрый день"
		mock_filter.side_effect = Exception("Ошибка фильтрации")
		
		# Функция должна обрабатывать исключения
		with pytest.raises(Exception, match="Ошибка фильтрации"):
			get_main_page_data('2023-12-31')


# Тесты для функции get_events_page_data
class TestGetEventsPageData:
	"""Тесты для функции get_events_page_data"""
	
	@patch('src.views.filter_of_date_event')
	@patch('src.views.receipts')
	@patch('src.views.total_expenses')
	@patch('src.views.expenses_by_category')
	@patch('src.views.top_and_other_expenses')
	@patch('src.views.read_user_json')
	@patch('src.views.exchange_rate')
	@patch('src.views.stock_price')
	def test_get_events_page_data_success(
			self, mock_stock, mock_exchange, mock_read_json,
			mock_top_other, mock_expenses_cat, mock_total_exp,
			mock_receipts, mock_filter_event
	):
		"""Тест успешного выполнения get_events_page_data"""
		# Настраиваем моки для доходов
		mock_income_df = pd.DataFrame({
			'Сумма платежа': [5000, 3000],
			'Категория': ['Зарплата', 'Бонус']
		})
		
		# Настраиваем моки для расходов
		mock_expenses_df = pd.DataFrame({
			'Сумма платежа': [-1000, -2000],
			'Категория': ['Еда', 'Транспорт']
		})
		
		# Настраиваем side_effect для filter_of_date_event
		def filter_side_effect(date_str, period='M', transaction_type='expenses'):
			if transaction_type == 'income':
				return mock_income_df
			return mock_expenses_df
		
		mock_filter_event.side_effect = filter_side_effect
		
		# Настраиваем остальные моки
		mock_receipts.return_value = {
			"total_amount": 8000,
			"main": [
				{"category": "Зарплата", "amount": 5000},
				{"category": "Бонус", "amount": 3000}
			]
		}
		
		mock_total_exp.return_value = 3000
		
		mock_expenses_cat_df = pd.DataFrame({
			'category': ['Еда', 'Транспорт', 'Наличные'],
			'amount': [1500, 1000, 500]
		})
		mock_expenses_cat.return_value = mock_expenses_cat_df
		
		mock_top_other.return_value = (
			pd.DataFrame({'category': ['Еда', 'Транспорт'], 'amount': [1500, 1000]}),
			500,
			pd.DataFrame({'category': ['Наличные'], 'amount': [500]})
		)
		
		mock_read_json.return_value = {
			'user_currencies': ['USD'],
			'user_stocks': ['AAPL']
		}
		
		mock_exchange.return_value = [{'currency': 'USD', 'rate': 75.5}]
		mock_stock.return_value = [{'stock': 'AAPL', 'price': 150.25}]
		
		# Вызываем функцию
		result = get_events_page_data('2023-12-31', 'M')
		
		# Проверяем структуру результата
		assert isinstance(result, dict)
		assert 'expenses' in result
		assert 'income' in result
		assert 'currency_rates' in result
		assert 'stock_prices' in result
		
		# Проверяем структуру expenses
		expenses = result['expenses']
		assert 'total_amount' in expenses
		assert 'main' in expenses
		assert 'transfers_and_cash' in expenses
		assert expenses['total_amount'] == 3000
		
		# Проверяем main
		assert 'categories' in expenses['main']
		assert 'other' in expenses['main']
		assert len(expenses['main']['categories']) == 2
		assert expenses['main']['other'] == 500
		
		# Проверяем income
		assert result['income']['total_amount'] == 8000
		assert len(result['income']['main']) == 2
		
		# Проверяем вызовы функций
		assert mock_filter_event.call_count == 2
		mock_receipts.assert_called_once_with(mock_income_df)
		mock_total_exp.assert_called_once_with(mock_expenses_df)
		mock_expenses_cat.assert_called_once_with(mock_expenses_df)
		mock_top_other.assert_called_once_with(mock_expenses_cat_df)
		mock_read_json.assert_called_once()
		mock_exchange.assert_called_once()
		mock_stock.assert_called_once()
	
	@patch('src.views.filter_of_date_event')
	@patch('src.views.read_user_json')
	def test_get_events_page_data_different_periods(
			self, mock_read_json, mock_filter_event
	):
		"""Тест с разными периодами"""
		mock_filter_event.return_value = pd.DataFrame()
		mock_read_json.return_value = {'user_currencies': [], 'user_stocks': []}
		
		# Мокаем остальные функции
		with patch('src.views.receipts') as mock_receipts, \
				patch('src.views.total_expenses') as mock_total_exp, \
				patch('src.views.expenses_by_category') as mock_expenses_cat, \
				patch('src.views.top_and_other_expenses') as mock_top_other, \
				patch('src.views.exchange_rate') as mock_exchange, \
				patch('src.views.stock_price') as mock_stock:
			mock_receipts.return_value = {"total_amount": 0, "main": []}
			mock_total_exp.return_value = 0
			mock_expenses_cat.return_value = pd.DataFrame(columns=['category', 'amount'])
			mock_top_other.return_value = (pd.DataFrame(), 0, pd.DataFrame())
			mock_exchange.return_value = []
			mock_stock.return_value = []
			
			# Тестируем разные периоды
			periods = ['W', 'M', 'Y', 'ALL']
			for period in periods:
				result = get_events_page_data('2023-12-31', period)
				assert isinstance(result, dict)
				# Проверяем что filter_of_date_event вызван с правильным периодом
				assert mock_filter_event.call_args[0][1] == period
	
	@patch('src.views.filter_of_date_event')
	@patch('src.views.read_user_json')
	def test_get_events_page_data_empty_data(
			self, mock_read_json, mock_filter_event
	):
		"""Тест с пустыми данными"""
		empty_df = pd.DataFrame()
		mock_filter_event.return_value = empty_df
		mock_read_json.return_value = {'user_currencies': [], 'user_stocks': []}
		
		# Мокаем остальные функции
		with patch('src.views.receipts') as mock_receipts, \
				patch('src.views.total_expenses') as mock_total_exp, \
				patch('src.views.expenses_by_category') as mock_expenses_cat, \
				patch('src.views.top_and_other_expenses') as mock_top_other, \
				patch('src.views.exchange_rate') as mock_exchange, \
				patch('src.views.stock_price') as mock_stock:
			mock_receipts.return_value = {"total_amount": 0, "main": []}
			mock_total_exp.return_value = 0
			mock_expenses_cat.return_value = pd.DataFrame(columns=['category', 'amount'])
			mock_top_other.return_value = (pd.DataFrame(), 0, pd.DataFrame())
			mock_exchange.return_value = []
			mock_stock.return_value = []
			
			# Вызываем функцию
			result = get_events_page_data('2023-12-31')
			
			# Проверяем что функция не падает
			assert isinstance(result, dict)
			assert result['expenses']['total_amount'] == 0
			assert result['income']['total_amount'] == 0
			assert result['expenses']['main']['other'] == 0


# Тесты на граничные случаи
def test_views_import():
	"""Тест что модуль корректно импортируется"""
	from src import views
	assert views is not None
	assert hasattr(views, 'get_main_page_data')
	assert hasattr(views, 'get_events_page_data')


# Тест на обработку неправильных входных данных
class TestViewsEdgeCases:
	"""Тесты на граничные случаи views.py"""
	
	@patch('src.views.times')
	@patch('src.views.filter_of_date_main')
	def test_get_main_page_data_invalid_date_format(
			self, mock_filter, mock_times, mock_datetime
	):
		"""Тест с некорректным форматом даты"""
		mock_times.return_value = "Добрый день"
		mock_filter.side_effect = ValueError("Неверный формат даты")
		
		# Функция должна пробросить исключение
		with pytest.raises(ValueError, match="Неверный формат даты"):
			get_main_page_data('неправильная-дата')
	
	@patch('src.views.filter_of_date_event')
	def test_get_events_page_data_invalid_period(
			self, mock_filter_event
	):
		"""Тест с некорректным периодом"""
		mock_filter_event.side_effect = ValueError("Неизвестный период")
		
		with pytest.raises(ValueError, match="Неизвестный период"):
			get_events_page_data('2023-12-31', 'INVALID')


@patch('src.views.filter_of_date_event')
@patch('src.views.receipts')
@patch('src.views.total_expenses')
@patch('src.views.expenses_by_category')
@patch('src.views.top_and_other_expenses')
@patch('src.views.read_user_json')
@patch('src.views.exchange_rate')
@patch('src.views.stock_price')
def test_get_events_page_data_complete_coverage(
		mock_stock, mock_exchange, mock_read_json,
		mock_top_other, mock_expenses_cat, mock_total_exp,
		mock_receipts, mock_filter_event
):
	"""Тест для полного покрытия get_events_page_data (строк 76-86)"""
	# Настраиваем сложные данные для покрытия всех путей
	
	# 1. DataFrame для доходов с разными типами данных
	mock_income_df = pd.DataFrame({
		'Сумма платежа': [10000.55, 5000.33, 2500.77],
		'Категория': ['Зарплата', 'Фриланс', 'Инвестиции']
	})
	
	# 2. DataFrame для расходов с большим количеством категорий
	mock_expenses_df = pd.DataFrame({
		'Сумма платежа': [-1500.25, -2000.50, -750.75, -3000.00, -500.25, -800.50, -1200.75, -900.00],
		'Категория': [
			'Еда', 'Транспорт', 'Развлечения', 'Одежда',
			'Образование', 'Здоровье', 'Наличные', 'Переводы'
		]
	})
	
	def filter_side_effect(date_str, period='M', transaction_type='expenses'):
		if transaction_type == 'income':
			return mock_income_df
		return mock_expenses_df
	
	mock_filter_event.side_effect = filter_side_effect
	
	# 3. Моки для остальных функций
	
	# receipts возвращает данные с округлением
	mock_receipts.return_value = {
		"total_amount": 17501,  # 10000.55 + 5000.33 + 2500.77 = 17501.65 -> округлено до 17501
		"main": [
			{"category": "Зарплата", "amount": 10001},
			{"category": "Фриланс", "amount": 5000},
			{"category": "Инвестиции", "amount": 2501}
		]
	}
	
	# total_expenses с большей суммой
	mock_total_exp.return_value = 10653  # Сумма всех расходов
	
	# expenses_by_category с отсортированными данными
	mock_expenses_cat_df = pd.DataFrame({
		'category': [
			'Еда', 'Транспорт', 'Одежда', 'Развлечения',
			'Здоровье', 'Образование', 'Наличные', 'Переводы'
		],
		'amount': [3000, 2500, 2000, 1500, 1200, 900, 800, 553]
	})
	mock_expenses_cat.return_value = mock_expenses_cat_df
	
	# top_and_other_expenses с разделением на топ-7, остальное и наличные/переводы
	# Топ-7 категорий
	top_df = pd.DataFrame({
		'category': ['Еда', 'Транспорт', 'Одежда', 'Развлечения', 'Здоровье', 'Образование', 'Наличные'],
		'amount': [3000, 2500, 2000, 1500, 1200, 900, 800]
	})
	
	# Остальная сумма (только категория 'Переводы' не вошла в топ-7)
	other_sum = 553  # Только 'Переводы'
	
	# Наличные и переводы
	cash_df = pd.DataFrame({
		'category': ['Наличные', 'Переводы'],
		'amount': [800, 553]
	})
	
	mock_top_other.return_value = (top_df, other_sum, cash_df)
	
	# Настройки пользователя
	mock_read_json.return_value = {
		'user_currencies': ['USD', 'EUR', 'CNY'],
		'user_stocks': ['AAPL', 'GOOGL', 'TSLA', 'MSFT']
	}
	
	# Курсы валют
	mock_exchange.return_value = [
		{'currency': 'USD', 'rate': 75.50},
		{'currency': 'EUR', 'rate': 82.30},
		{'currency': 'CNY', 'rate': 10.45}
	]
	
	# Цены акций
	mock_stock.return_value = [
		{'stock': 'AAPL', 'price': 150.25},
		{'stock': 'GOOGL', 'price': 135.50},
		{'stock': 'TSLA', 'price': 240.75},
		{'stock': 'MSFT', 'price': 330.20}
	]
	
	# ВЫЗЫВАЕМ ФУНКЦИЮ
	result = get_events_page_data('2023-12-31', 'M')
	
	# Проверяем структуру
	assert 'expenses' in result
	assert 'income' in result
	assert 'currency_rates' in result
	assert 'stock_prices' in result
	
	# Проверяем детали расходов
	expenses = result['expenses']
	assert expenses['total_amount'] == 10653
	assert len(expenses['main']['categories']) == 7  # Топ-7
	assert expenses['main']['other'] == 553  # Остальное
	assert len(expenses['transfers_and_cash']) == 2  # Наличные и переводы
	
	# Проверяем доходы
	income = result['income']
	assert income['total_amount'] == 17501
	assert len(income['main']) == 3
	
	# Проверяем курсы и акции
	assert len(result['currency_rates']) == 3
	assert len(result['stock_prices']) == 4
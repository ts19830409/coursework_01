import unittest
import pytest
import pandas as pd
import json
import os
import tempfile
import sys
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock, mock_open
from typing import Dict, List, Any

# Добавляем путь к проекту
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.reports import (
	report_to_file,
	main_report_function,
	filter_last_3_months,
	spending_by_category,
	spending_by_weekday,
	spending_by_workday
)


@pytest.fixture
def sample_transactions() -> pd.DataFrame:
	"""Фикстура с тестовыми транзакциями"""
	data = {
		'Дата операции': [
			'01.10.2023 12:00:00',  # Воскресенье
			'02.10.2023 13:00:00',  # Понедельник
			'03.10.2023 14:00:00',  # Вторник
			'04.10.2023 15:00:00',  # Среда
			'07.10.2023 16:00:00',  # Суббота
			'08.10.2023 17:00:00',  # Воскресенье
		],
		'Категория': [
			'Супермаркеты',
			'Рестораны',
			'Супермаркеты',
			'Транспорт',
			'Развлечения',
			'Супермаркеты'
		],
		'Сумма платежа': [-1500.0, -2500.0, -1800.0, -500.0, -3000.0, -1200.0],
		'Статус': ['OK', 'OK', 'OK', 'OK', 'OK', 'OK']
	}
	return pd.DataFrame(data)


@pytest.fixture
def sample_transactions_with_errors() -> pd.DataFrame:
	"""Фикстура с транзакциями, включая некорректные"""
	data = {
		'Дата операции': [
			'01.10.2023 12:00:00',
			'02.10.2023 13:00:00',
			'некорректная_дата',  # Ошибочная дата
			'04.10.2023 15:00:00',
		],
		'Категория': ['Супермаркеты', 'Рестораны', 'Супермаркеты', 'Транспорт'],
		'Сумма платежа': [-1500.0, 2500.0, -1800.0, -500.0],  # Один положительный
		'Статус': ['OK', 'FAILED', 'OK', 'OK']  # Один FAILED
	}
	return pd.DataFrame(data)


@pytest.fixture
def empty_dataframe() -> pd.DataFrame:
	"""Фикстура с пустым DataFrame"""
	return pd.DataFrame(columns=['Дата операции', 'Категория', 'Сумма платежа', 'Статус'])


# ==================== МОКИ ДЛЯ ВНЕШНИХ ЗАВИСИМОСТЕЙ ====================

@pytest.fixture
def mock_get_clean_data():
	"""Мок для функции get_clean_data"""
	with patch('src.reports.get_clean_data') as mock:
		yield mock


@pytest.fixture
def mock_logger():
	"""Мок для логгера"""
	with patch('src.reports.logger') as mock_logger:
		yield mock_logger


# ==================== ИСПРАВЛЕННЫЕ ТЕСТЫ ====================

class TestReportDecorator:
	"""Тесты декоратора report_to_file"""
	
	@pytest.mark.parametrize("filename,expected_filename", [
		(None, "test_function.json"),
		("custom_name.json", "custom_name.json"),
	])
	def test_decorator_filename(self, filename, expected_filename, tmpdir):
		"""Параметризованный тест имен файлов в декораторе"""
		# Мокаем все внешние зависимости
		with patch('src.reports.os.makedirs') as mock_makedirs, \
				patch('src.reports.logger') as mock_logger, \
				patch('builtins.open', mock_open()) as mock_file:
			# Создаем декоратор
			decorator = report_to_file(filename)
			
			# Создаем тестовую функцию
			@decorator
			def test_function():
				return pd.DataFrame({'test': [1, 2, 3]})
			
			# Вызываем функцию
			result = test_function()
			
			# Проверяем, что директория была создана
			mock_makedirs.assert_called_once_with("reports", exist_ok=True)
			
			# Проверяем, что файл пытались сохранить с правильным именем
			# Используем ANY для пути, так как в Windows и Unix разные разделители
			mock_file.assert_called_once()
			call_args = mock_file.call_args[0]
			assert call_args[0].endswith(expected_filename)  # Проверяем имя файла
			assert call_args[1] == 'w'  # Проверяем режим
			assert mock_file.call_args[1]['encoding'] == 'utf-8'  # Проверяем кодировку
	
	def test_decorator_with_exception(self):
		"""Тест декоратора при возникновении исключения"""
		decorator = report_to_file()
		
		@decorator
		def failing_function():
			raise ValueError("Test error")
		
		# Мокаем все, чтобы не создавать реальные файлы
		with patch('src.reports.os.makedirs'), \
				patch('builtins.open', mock_open()), \
				patch('src.reports.json.dump'):
			# Должно подняться исключение
			with pytest.raises(ValueError, match="Test error"):
				failing_function()


class TestFilterLast3Months:
	"""Тесты функции filter_last_3_months"""
	
	@pytest.fixture
	def date_range_data_fixed(self):
		"""Фикстура с фиксированными датами для точного тестирования"""
		# Создаем даты, которые точно попадают в 90-дневный интервал
		base_date = datetime(2023, 10, 1)
		dates = []
		
		# 0 дней от базовой даты (01.10.2023) - внутри 90 дней от 01.12.2023
		# 10 дней от базовой даты (11.10.2023) - внутри
		# 20 дней (21.10.2023) - внутри
		# 30 дней (31.10.2023) - внутри
		# 40 дней (10.11.2023) - внутри
		# 50 дней (20.11.2023) - внутри
		# 60 дней (30.11.2023) - внутри
		# 70 дней (10.12.2023) - НЕ внутри (больше 01.12.2023)
		# 80 дней (20.12.2023) - НЕ внутри
		# 90 дней (30.12.2023) - НЕ внутри
		# 100 дней (09.01.2024) - НЕ внутри
		# 110 дней (19.01.2024) - НЕ внутри
		
		for i in range(12):
			date = base_date + timedelta(days=i * 10)
			dates.append(date.strftime('%d.%m.%Y %H:%M:%S'))
		
		return pd.DataFrame({
			'Дата операции': dates,
			'Категория': ['Тест'] * 12,
			'Сумма платежа': [-100.0] * 12,
			'Статус': ['OK'] * 12
		})
	
	@pytest.mark.parametrize("end_date_str,expected_count", [
		("2023-12-01", 7),  # 7 дат за последние 90 дней от 1 декабря (01.10 - 30.11)
		("2023-11-01", 4),  # 4 даты за последние 90 дней от 1 ноября (01.10 - 31.10)
	])
	def test_filter_date_ranges(self, date_range_data_fixed, end_date_str, expected_count):
		"""Параметризованный тест фильтрации по датам"""
		result = filter_last_3_months(date_range_data_fixed, end_date_str)
		assert len(result) == expected_count
	
		
	def test_filter_empty_dataframe(self, empty_dataframe):
		"""Тест фильтрации пустого DataFrame"""
		result = filter_last_3_months(empty_dataframe, "2023-10-01")
		assert len(result) == 0
		assert 'Дата операции' in result.columns


class TestSpendingByWeekday:
	"""Тесты функции spending_by_weekday"""
	
	@pytest.mark.parametrize("transactions_count", [1, 7])
	def test_different_data_sizes_with_data(self, transactions_count):
		"""Тест с данными"""
		dates = []
		for i in range(transactions_count):
			day = i + 1
			dates.append(f'{day:02d}.10.2023 12:00:00')
		
		df = pd.DataFrame({
			'Дата операции': dates,
			'Категория': ['Тест'] * transactions_count,
			'Сумма платежа': [-100.0] * transactions_count,
			'Статус': ['OK'] * transactions_count
		})
		
		# Конвертируем даты
		df['Дата операции'] = pd.to_datetime(df['Дата операции'], format='%d.%m.%Y %H:%M:%S')
		
		result = spending_by_weekday(df)
		
		assert not result.empty
		assert list(result.columns) == ['День недели', 'Средняя сумма']
	
	def test_empty_dataframe(self):
		"""Тест с пустым DataFrame"""
		# Для пустого DataFrame нужно создать колонку с датой правильного типа
		df = pd.DataFrame({
			'Дата операции': pd.to_datetime([]),
			'Категория': pd.Series([], dtype='object'),
			'Сумма платежа': pd.Series([], dtype='float64'),
			'Статус': pd.Series([], dtype='object')
		})
		
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_weekday(df)
			assert result.empty
			assert list(result.columns) == ['День недели', 'Средняя сумма']
	
	def test_weekday_calculation(self, sample_transactions):
		"""Тест расчета по дням недели"""
		df = sample_transactions.copy()
		df['Дата операции'] = pd.to_datetime(df['Дата операции'], format='%d.%m.%Y %H:%M:%S')
		
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_weekday(df)
			
			# Проверяем структуру результата
			assert not result.empty
			assert list(result.columns) == ['День недели', 'Средняя сумма']
			assert len(result) <= 7  # Не больше 7 дней недели
			
			# Проверяем правильность дней недели
			days_russian = ['Понедельник', 'Вторник', 'Среда', 'Четверг',
			                'Пятница', 'Суббота', 'Воскресенье']
			for day in result['День недели']:
				assert day in days_russian
	
	def test_average_calculation(self):
		"""Тест правильности расчета среднего"""
		# Создаем данные с известным средним
		df = pd.DataFrame({
			'Дата операции': [
				'02.10.2023 12:00:00',  # Понедельник
				'09.10.2023 12:00:00',  # Понедельник
				'03.10.2023 12:00:00',  # Вторник
			],
			'Категория': ['Тест'] * 3,
			'Сумма платежа': [-100.0, -300.0, -200.0],  # Среднее понедельник: 200, вторник: 200
			'Статус': ['OK'] * 3
		})
		
		df['Дата операции'] = pd.to_datetime(df['Дата операции'], format='%d.%m.%Y %H:%M:%S')
		
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_weekday(df)
			
			# Находим среднее для понедельника
			monday_avg = result[result['День недели'] == 'Понедельник']['Средняя сумма'].iloc[0]
			assert monday_avg == 200.0  # (100 + 300) / 2


class TestSpendingByWorkday:
	"""Тесты функции spending_by_workday"""
	
	@pytest.mark.parametrize("date_str,expected_day_type", [
		("02.10.2023 12:00:00", "Рабочий день"),  # Понедельник
		("03.10.2023 12:00:00", "Рабочий день"),  # Вторник
		("04.10.2023 12:00:00", "Рабочий день"),  # Среда
		("05.10.2023 12:00:00", "Рабочий день"),  # Четверг
		("06.10.2023 12:00:00", "Рабочий день"),  # Пятница
		("07.10.2023 12:00:00", "Выходной день"),  # Суббота
		("08.10.2023 12:00:00", "Выходной день"),  # Воскресенье
	])
	def test_day_type_classification(self, date_str, expected_day_type):
		"""Параметризованный тест классификации дней"""
		df = pd.DataFrame({
			'Дата операции': [date_str],
			'Категория': ['Тест'],
			'Сумма платежа': [-100.0],
			'Статус': ['OK']
		})
		
		df['Дата операции'] = pd.to_datetime(df['Дата операции'], format='%d.%m.%Y %H:%M:%S')
		
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_workday(df)
			
			assert not result.empty
			assert expected_day_type in result['Тип дня'].values
	
	def test_workday_vs_weekend_average(self):
		"""Тест сравнения средних расходов"""
		df = pd.DataFrame({
			'Дата операции': [
				'02.10.2023 12:00:00',  # Понедельник (рабочий)
				'03.10.2023 12:00:00',  # Вторник (рабочий)
				'07.10.2023 12:00:00',  # Суббота (выходной)
				'08.10.2023 12:00:00',  # Воскресенье (выходной)
			],
			'Категория': ['Тест'] * 4,
			'Сумма платежа': [-100.0, -300.0, -200.0, -400.0],
			'Статус': ['OK'] * 4
		})
		
		df['Дата операции'] = pd.to_datetime(df['Дата операции'], format='%d.%m.%Y %H:%M:%S')
		
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_workday(df)
			
			# Проверяем расчет средних
			workday_avg = result[result['Тип дня'] == 'Рабочий день']['Средняя сумма'].iloc[0]
			weekend_avg = result[result['Тип дня'] == 'Выходной день']['Средняя сумма'].iloc[0]
			
			assert workday_avg == 200.0  # (100 + 300) / 2
			assert weekend_avg == 300.0  # (200 + 400) / 2
	
	def test_empty_result_structure(self):
		"""Тест структуры пустого результата"""
		# Создаем DataFrame с правильным типом даты
		df = pd.DataFrame({
			'Дата операции': pd.to_datetime([]),
			'Категория': pd.Series([], dtype='object'),
			'Сумма платежа': pd.Series([], dtype='float64'),
			'Статус': pd.Series([], dtype='object')
		})
		
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_workday(df)
			assert result.empty
			assert list(result.columns) == ['Тип дня', 'Средняя сумма']


class TestLogging:
	"""Тесты логирования"""
	
	def test_logging_in_decorator(self):
		"""Тест логирования в декораторе"""
		decorator = report_to_file()
		
		@decorator
		def test_func():
			return pd.DataFrame({'test': [1]})
		
		with patch('src.reports.logger') as mock_logger, \
				patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			test_func()
			
			# Проверяем вызовы логирования
			mock_logger.info.assert_any_call("Начало сохранения JSON файла")
			mock_logger.debug.assert_called_with("JSON-файл сохранен")
	
	def test_logging_in_functions(self):
		"""Тест логирования в функциях отчетов"""
		# Создаем тестовые данные
		df = pd.DataFrame({
			'Дата операции': ['01.10.2023 12:00:00'],
			'Категория': ['Тест'],
			'Сумма платежа': [-100.0],
			'Статус': ['OK']
		})
		df['Дата операции'] = pd.to_datetime(df['Дата операции'], format='%d.%m.%Y %H:%M:%S')
		
		# Мокаем логгер
		with patch('src.reports.logger') as mock_logger, \
				patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			spending_by_category(df, "Тест")
			
			# Проверяем вызовы логгера в функции
			mock_logger.info.assert_any_call("Начат сбор данных для фильтрации расходов по категории")
			mock_logger.info.assert_any_call("Ответ сформирован")


class TestEdgeCases:
	"""Тесты граничных случаев"""
	
	def test_spending_by_category_with_mock_logger(self):
		"""Тест функции spending_by_category с моканным логгером"""
		df = pd.DataFrame({
			'Дата операции': pd.to_datetime(['2023-10-01']),
			'Категория': ['Тест'],
			'Сумма платежа': [-100.0],
			'Статус': ['OK']
		})
		
		with patch('src.reports.logger') as mock_logger, \
				patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_category(df, "Тест")
			
			# Проверяем вызовы логгера
			mock_logger.info.assert_any_call("Начат сбор данных для фильтрации расходов по категории")
			mock_logger.info.assert_any_call("Ответ сформирован")
			assert not result.empty
	
	def test_spending_by_category_empty_result(self):
		"""Тест spending_by_category с несуществующей категорией"""
		df = pd.DataFrame({
			'Дата операции': pd.to_datetime(['2023-10-01']),
			'Категория': ['Другая'],
			'Сумма платежа': [-100.0],
			'Статус': ['OK']
		})
		
		with patch('src.reports.logger') as mock_logger, \
				patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			result = spending_by_category(df, "Несуществующая")
			
			# Проверяем, что был вызов info с сообщением "Нет данных"
			# Используем any_call так как могут быть другие вызовы логгера
			calls = [call.args[0] for call in mock_logger.info.call_args_list]
			assert "Нет данных" in calls
			assert result.empty


# ==================== ИНТЕГРАЦИОННЫЕ ТЕСТЫ ====================

class TestIntegration:
	"""Интеграционные тесты"""
	
	def test_full_pipeline(self, mock_get_clean_data, sample_transactions):
		"""Полный тест потока данных"""
		mock_get_clean_data.return_value = sample_transactions
		
		# Запускаем полный поток с моками для сохранения файлов
		with patch('builtins.open', mock_open()), \
				patch('src.reports.os.makedirs'), \
				patch('src.reports.json.dump'):
			df = main_report_function()
			df_filtered = filter_last_3_months(df, "2023-10-10")
			
			# Проверяем каждую функцию отчетности
			category_report = spending_by_category(df_filtered, "Супермаркеты")
			weekday_report = spending_by_weekday(df_filtered)
			workday_report = spending_by_workday(df_filtered)
			
			# Проверяем, что все отчеты созданы
			assert not category_report.empty
			assert not weekday_report.empty
			assert not workday_report.empty
			
			# Проверяем структуры
			assert list(category_report.columns) == ['Категория', 'Сумма']
			assert list(weekday_report.columns) == ['День недели', 'Средняя сумма']
			assert list(workday_report.columns) == ['Тип дня', 'Средняя сумма']
import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import numpy as np



from src.services import (
	main_service_function,
	increased_cashback,
	simple_search,
	find_phone_transactions,
	find_person_transfers
)


# ==================== ТЕСТЫ ДЛЯ main_service_function ====================

@patch('src.services.get_clean_data')
def test_main_service_function_success(mock_get_clean):
    """Тест main_service_function"""
    # Подготовка тестовых данных
    test_data = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00', '02.01.2023 12:00:00', '03.01.2023 12:00:00'],
        'Номер карты': ['****1234', '****5678', '****1234'],
        'Статус': ['OK', 'FAILED', 'OK'],
        'Сумма платежа': [-1000.0, -500.0, 3000.0],  # Одна положительная
        'Категория': ['Супермаркеты', 'Рестораны', 'Пополнение'],
        'Описание': ['Магнит', 'Кафе', 'Пополнение']
    })
    
    mock_get_clean.return_value = test_data
    
    result = main_service_function()
    
    # Проверки
    assert 'Номер карты' not in result.columns
    assert all(result['Статус'] == 'OK')
    assert all(result['Сумма платежа'] < 0)  # Только расходы
    assert len(result) == 1  # Только первая строка подходит
    
    print("✓ main_service_function отфильтровала данные правильно")

@patch('src.services.get_clean_data')
def test_main_service_function_empty_result(mock_get_clean):
    """Тест когда нет подходящих транзакций"""
    # Все транзакции не подходят
    test_data = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Номер карты': ['****1234'],
        'Статус': ['FAILED'],  # Не OK
        'Сумма платежа': [1000.0],  # Положительная
        'Категория': ['Пополнение'],
        'Описание': ['Пополнение']
    })
    
    mock_get_clean.return_value = test_data
    
    result = main_service_function()
    
    assert len(result) == 0  # Пустой DataFrame
    print("✓ main_service_function возвращает пустой DataFrame когда нет подходящих транзакций")

# ==================== ДЕТАЛЬНЫЕ ТЕСТЫ ЛОГГИРОВАНИЯ ====================

def test_increased_cashback_all_log_messages():
    """Тест всех сообщений логгера в increased_cashback"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Супермаркеты'],
        'Описание': ['Магнит']
    })
    
    with patch('src.services.logger') as mock_logger:
        increased_cashback(df, 2023, 1)
        
        # Проверяем что были вызовы info
        assert mock_logger.info.call_count >= 2
        print(f"✓ increased_cashback делает {mock_logger.info.call_count} записей в лог")


def test_increased_cashback_log_excluded_categories():
    """Тест логирования когда только исключенные категории"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Переводы'],  # Будет исключена
        'Описание': ['Перевод']
    })
    
    with patch('src.services.logger') as mock_logger:
        increased_cashback(df, 2023, 1)
        assert mock_logger.info.called
        print("✓ increased_cashback логирует исключенные категории")


def test_find_person_transfers_multiple_results():
    """Тест нескольких переводов физлицам"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00', '02.01.2023 12:00:00', '03.01.2023 12:00:00'],
        'Статус': ['OK', 'OK', 'OK'],
        'Сумма платежа': [-1000.0, -2000.0, -3000.0],
        'Категория': ['Переводы', 'Переводы', 'Платежи'],  # Только первые 2
        'Описание': ['Иван С.', 'Петр А.', 'Не перевод']  # Только первые 2
    })
    
    with patch('src.services.logger'):
        result = find_person_transfers(df)
        
        assert "person_transfers" in result
        assert len(result["person_transfers"]) == 2
        print(f"✓ find_person_transfers нашел {len(result['person_transfers'])} переводов")

def test_find_person_transfers_complex_names():
    """Тест сложных имен"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Переводы'],
        'Описание': ['Анна-Мария В.']  # Двойное имя
    })
    
    with patch('src.services.logger'):
        result = find_person_transfers(df)
        
        assert "person_transfers" in result
        assert len(result["person_transfers"]) == 1
        print("✓ find_person_transfers нашел перевод с двойным именем")


def test_find_phone_transactions_multiple_phones():
    """Тест нескольких телефонов в одном описании"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Разное'],
        'Описание': ['Такси +7 999 111-22-33 и доставка +7 888 444-55-66']
    })
    
    with patch('src.services.logger'):
        result = find_phone_transactions(df)
        assert "phone_transactions" in result
        assert len(result["phone_transactions"]) == 1  # Одна транзакция
    print("✓ find_phone_transactions нашел транзакцию с несколькими телефонами")


def test_simple_search_special_characters():
    """Тест поиска со спецсимволами"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Супермаркеты'],
        'Описание': ['Магнит (ул. Ленина)']
    })
    
    with patch('src.services.logger'):
        # Поиск части строки со спецсимволами
        result = simple_search(df, "Ленина")
        assert "found_transactions" in result
        assert len(result["found_transactions"]) == 1
    print("✓ simple_search работает со спецсимволами")

def test_increased_cashback_single_category():
    """Тест когда только одна категория"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00', '02.01.2023 12:00:00'],
        'Статус': ['OK', 'OK'],
        'Сумма платежа': [-1000.0, -2000.0],
        'Категория': ['Супермаркеты', 'Супермаркеты'],  # Одна категория
        'Описание': ['Магнит', 'Пятерочка']
    })
    
    with patch('src.services.logger'):
        result = increased_cashback(df, 2023, 1)
        assert isinstance(result, dict)
        assert len(result) == 1  # Одна категория в топе
    print(f"✓ increased_cashback с одной категорией: {result}")

def test_increased_cashback_zero_sum():
    """Тест когда сумма платежа 0 (крайний случай)"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [0.0],  # Ноль
        'Категория': ['Супермаркеты'],
        'Описание': ['Магнит']
    })
    
    with patch('src.services.logger'):
        result = increased_cashback(df, 2023, 1)
        # Может вернуть пустой словарь или категорию с 0 кешбэком
        print(f"✓ increased_cashback с нулевой суммой: {result}")


def test_find_person_transfers_case_sensitive_name():
    """Тест что имя должно быть с заглавной буквы"""
    df = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Переводы'],
        'Описание': ['иван с.']  # строчные буквы - не должен найти
    })

    with patch('src.services.logger'):
        result = find_person_transfers(df)
        assert result == {}  # Не должен найти

    # А теперь с заглавными
    df2 = pd.DataFrame({
        'Дата операции': ['01.01.2023 12:00:00'],
        'Статус': ['OK'],
        'Сумма платежа': [-1000.0],
        'Категория': ['Переводы'],
        'Описание': ['Иван С.']  # заглавные - должен найти
    })

    with patch('src.services.logger'):
        result2 = find_person_transfers(df2)
        assert "person_transfers" in result2
        assert len(result2["person_transfers"]) == 1

    print("✓ Регулярка чувствительна к регистру")


def test_increased_cashback_datetime_conversion_errors():
    """Тест обработки ошибок конвертации даты"""
    df = pd.DataFrame({
        'Дата операции': ['неправильная дата', 'еще одна ошибка'],
        'Статус': ['OK', 'OK'],
        'Сумма платежа': [-1000.0, -2000.0],
        'Категория': ['Супермаркеты', 'Рестораны'],
        'Описание': ['Магнит', 'Кафе']
    })

    with patch('src.services.logger'):
        result = increased_cashback(df, 2023, 1)
        # errors='coerce' превратит ошибки в NaT
        assert result == {}  # Не найдет данные за 2023-01
    print("✓ errors='coerce' обработал неправильные даты")


def test_increased_cashback_groupby_empty():
    """Тест groupby на пустом DataFrame"""
    df = pd.DataFrame({
        'Дата операции': [],
        'Статус': [],
        'Сумма платежа': [],
        'Категория': [],
        'Описание': []
    })

    with patch('src.services.logger'):
        result = increased_cashback(df, 2023, 1)
        assert result == {}
    print("✓ Обработал пустой DataFrame")


def test_all_functions_empty_dataframe():
    """Тест всех функций с пустым DataFrame"""
    empty_df = pd.DataFrame(columns=['Дата операции', 'Статус', 'Сумма платежа', 'Категория', 'Описание'])

    with patch('src.services.logger'):
        # 1. increased_cashback
        result1 = increased_cashback(empty_df, 2023, 1)
        assert result1 == {}

        # 2. simple_search
        result2 = simple_search(empty_df, "тест")
        assert result2 == {}

        # 3. find_phone_transactions
        result3 = find_phone_transactions(empty_df)
        assert result3 == {}

        # 4. find_person_transfers
        result4 = find_person_transfers(empty_df)
        assert result4 == {}

    print("✓ Все функции работают с пустым DataFrame")


import pytest
import json
from unittest.mock import Mock, patch
import pandas as pd
from datetime import datetime

from src.views import get_main_page_data, get_events_page_data


# Тесты для функции get_main_page_data
class TestGetMainPageData:
    """Тесты для главной страницы"""
    
    @patch('src.views.times')
    @patch('src.views.filter_of_date_main')
    @patch('src.views.total_expenses_cashback')
    @patch('src.views.top_transactions')
    @patch('src.views.get_user_settings')  # ИСПРАВЛЕНО: было read_user_json
    @patch('src.views.exchange_rate')
    @patch('src.views.stock_price')
    def test_get_main_page_data_success(self, mock_stock_price, mock_exchange_rate,
                                        mock_get_user_settings, mock_top_transactions,
                                        mock_total_expenses_cashback, mock_filter_of_date_main,
                                        mock_times):
        """Тест успешного формирования данных главной страницы"""
        # Mock данных
        mock_times.return_value = "Добрый день"
        
        mock_df = pd.DataFrame({'test': [1, 2, 3]})
        mock_filter_of_date_main.return_value = mock_df
        
        mock_total_expenses_cashback.return_value = {
            "cards": [
                {"last_digits": "1234", "total_spent": 1000, "cashback": 10}
            ]
        }
        
        mock_top_transactions.return_value = {
            "top_transactions": [
                {"date": "01.01.2023", "amount": 500, "category": "Еда", "description": "Ресторан"}
            ]
        }
        
        mock_get_user_settings.return_value = {
            'user_currencies': ['USD'],
            'user_stocks': ['AAPL']
        }
        
        mock_exchange_rate.return_value = [{"currency": "USD", "rate": 75.5}]
        mock_stock_price.return_value = [{"stock": "AAPL", "price": 150.25}]
        
        # Вызов функции
        result = get_main_page_data("2023-12-31 23:59:59")
        
        # Проверки
        assert isinstance(result, dict)
        assert result['greeting'] == "Добрый день"
        assert len(result['cards']) == 1
        assert len(result['top_transactions']) == 1
        assert len(result['currency_rates']) == 1
        assert len(result['stock_prices']) == 1
        
        # Проверяем вызовы
        mock_filter_of_date_main.assert_called_once_with("2023-12-31 23:59:59")
        mock_total_expenses_cashback.assert_called_once_with(mock_df)
        mock_top_transactions.assert_called_once_with(mock_df)
    





    @patch('src.views.times')
    @patch('src.views.filter_of_date_main')
    @patch('src.views.get_user_settings')  # ИСПРАВЛЕНО
    def test_get_main_page_data_exception_handling(self, mock_get_user_settings,
                                                  mock_filter_of_date_main,
                                                  mock_times):
        """Тест обработки исключений"""
        mock_times.return_value = "Добрый день"
        mock_filter_of_date_main.side_effect = Exception("Ошибка фильтрации")
        mock_get_user_settings.return_value = {}
        
        # Функция должна пробросить исключение
        with pytest.raises(Exception, match="Ошибка фильтрации"):
            get_main_page_data("2023-12-31 23:59:59")


# Тесты для функции get_events_page_data
class TestGetEventsPageData:
    """Тесты для страницы событий"""
    
    @patch('src.views.filter_of_date_event')
    @patch('src.views.receipts')
    @patch('src.views.total_expenses')
    @patch('src.views.expenses_by_category')
    @patch('src.views.top_and_other_expenses')
    @patch('src.views.get_user_settings')  # ИСПРАВЛЕНО
    @patch('src.views.exchange_rate')
    @patch('src.views.stock_price')
    def test_get_events_page_data_success(self, mock_stock_price, mock_exchange_rate,
                                         mock_get_user_settings, mock_top_and_other_expenses,
                                         mock_expenses_by_category, mock_total_expenses,
                                         mock_receipts, mock_filter_of_date_event):
        """Тест успешного формирования данных страницы событий"""
        # Mock данных
        mock_income_df = pd.DataFrame({'income': [1]})
        mock_expenses_df = pd.DataFrame({'expenses': [1]})
        
        # Настраиваем side_effect для filter_of_date_event
        def side_effect_filter(date, time_period, transaction_type):
            if transaction_type == 'income':
                return mock_income_df
            else:  # expenses
                return mock_expenses_df
        
        mock_filter_of_date_event.side_effect = side_effect_filter
        
        mock_receipts.return_value = {
            "total_amount": 50000,
            "main": [{"category": "Зарплата", "amount": 50000}]
        }
        
        mock_total_expenses.return_value = 25000
        
        mock_expenses_cat_df = pd.DataFrame({
            'category': ['Еда', 'Транспорт', 'Наличные'],
            'amount': [10000, 8000, 7000]
        })
        mock_expenses_by_category.return_value = mock_expenses_cat_df
        
        mock_top_df = pd.DataFrame({
            'category': ['Еда', 'Транспорт'],
            'amount': [10000, 8000]
        })
        mock_top_and_other_expenses.return_value = (
            mock_top_df,  # top expenses
            0,           # other sum
            pd.DataFrame({'category': ['Наличные'], 'amount': [7000]})  # cash transfers
        )
        
        mock_get_user_settings.return_value = {
            'user_currencies': ['USD'],
            'user_stocks': ['AAPL']
        }
        mock_exchange_rate.return_value = [{"currency": "USD", "rate": 75.5}]
        mock_stock_price.return_value = [{"stock": "AAPL", "price": 150.25}]
        
        # Вызов функции
        result = get_events_page_data("2023-12-31", period='M')
        
        # Проверки
        assert isinstance(result, dict)
        assert 'expenses' in result
        assert 'income' in result
        assert 'currency_rates' in result
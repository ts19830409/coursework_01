## Описание
Приложение для анализа банковских операций

## Функционал проекта.

### Пакет src

#### Модуль utils
Содержит вспомогательные функции для генерации JSON-ответов для Веб-страниц:

1. Функция чтения xlsx-файла:
**def get_data_from_excel() -> pd.DataFrame:**

2. Функция заполняющая пустые поля на прочерки (----):
**def get_clean_data() -> pd.DataFrame:**

3. Функция загрузки JSON-файла пользовательских настроек:
**def get_user_settings() -> dict:**

4. Функция для определения курса валют:
**def exchange_rate(settings: dict) -> list:**

5. Функция определения курса акций:
**def stock_price(settings: dict) -> list:**

6. Функция определения времени суток:
**def times() -> str:**

7. Функция фильтрации диапазона дат по введенной дате для страницы 'Главная':
**def filter_of_date_main(user_date: str) -> pd.DataFrame:**

8. Функция подсчета общей суммы расходов и кэшбэка по каждой карте:
**def total_expenses_cashback(df_of_period_main: pd.DataFrame) -> dict:**

9. Функция для определения топ-5 транзакций:
**def top_transactions(df_of_period_main: pd.DataFrame, n: int = 5) -> dict:**

10. Функция фильтрации диапазона дат по введенной дате для страницы 'События':
**def filter_of_date_event(user_date: str, time_period: str = "M", transaction_type: str = "expenses") -> pd.DataFrame:**

11. Функция подсчета общих расходов за период:
**def total_expenses(df_of_period_event: pd.DataFrame) -> int:**

12. Функция сортировки общей суммы для каждой категории:
**def expenses_by_category(df_of_period_event: pd.DataFrame) -> pd.DataFrame:**

13. Функция определения ТОП-7 затратных категорий,общей суммы остальных расходов, создания нового DataFrame по категориям 'Наличные' и 'Переводы':
**def top_and_other_expenses(df_expenses_by_category: pd.DataFrame, n: int = 5) -> tuple[pd.DataFrame, int, pd.DataFrame]:**

14. Функция расчета прихода:
**def receipts(df_income: pd.DataFrame) -> dict:**

#### Модуль views
Содержит Основные функции для генерации JSON-ответов для Веб-страниц:

1. Главная функция для страницы 'Главная':
**def get_main_page_data(datetime_str: str) -> dict:**

2. Главная функция для страницы 'События':
**def get_events_page_data(date_str: str, period: str = "M") -> dict:**

#### Пакет tests
Содержит модули test_utils и test_views для тестирования соответствующих модулей.
Тесты написаны с использованием Mock и patch, фикстур и параметризации.


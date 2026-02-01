## Описание
Приложение для анализа банковских операций

## Функционал проекта.

### Пакет src

#### Модуль utils
Содержит вспомогательные функции для генерации JSON-ответов для Веб-страниц:
1. Функция чтения xlsx-файла:
```
def get_data_from_excel() -> pd.DataFrame:
```
2. Функция заполняющая пустые поля на прочерки (----):
```
def get_clean_data() -> pd.DataFrame:
```
3. Функция загрузки JSON-файла пользовательских настроек:
```
def get_user_settings() -> dict:
```
4. Функция для определения курса валют:
```
def exchange_rate(settings: dict) -> list:
```
5. Функция определения курса акций:
```
def stock_price(settings: dict) -> list:
```
6. Функция определения времени суток:
```
def times() -> str:
```
7. Функция фильтрации диапазона дат по введенной дате для страницы 'Главная':
```
def filter_of_date_main(user_date: str) -> pd.DataFrame:
```
8. Функция подсчета общей суммы расходов и кэшбэка по каждой карте:
```
def total_expenses_cashback(df_of_period_main: pd.DataFrame) -> dict:
```
9. Функция для определения топ-5 транзакций:
```
def top_transactions(df_of_period_main: pd.DataFrame, n: int = 5) -> dict:
```
10. Функция фильтрации диапазона дат по введенной дате для страницы 'События':
```
def filter_of_date_event(user_date: str, time_period: str = "M", transaction_type: str = "expenses") -> pd.DataFrame:
```
11. Функция подсчета общих расходов за период:
```
def total_expenses(df_of_period_event: pd.DataFrame) -> int:
```
12. Функция сортировки общей суммы для каждой категории:
```
def expenses_by_category(df_of_period_event: pd.DataFrame) -> pd.DataFrame:
```
13. Функция определения ТОП-7 затратных категорий,общей суммы остальных расходов, создания нового DataFrame по категориям 'Наличные' и 'Переводы':
```
def top_and_other_expenses(df_expenses_by_category: pd.DataFrame, n: int = 5) -> tuple[pd.DataFrame, int, pd.DataFrame]:
```
14. Функция расчета прихода:
```
def receipts(df_income: pd.DataFrame) -> dict:
```

#### Модуль views
Содержит основные функции для генерации JSON-ответов для Веб-страниц:
1. Главная функция для страницы 'Главная':
```
def get_main_page_data(datetime_str: str) -> dict:
```
2. Главная функция для страницы 'События':
```
def get_events_page_data(date_str: str, period: str = "M") -> dict:
```

#### Модуль services
Содержит функции для страницы 'Сервисы':
1. Функция подготовки DataFrame для сервисов:
```
def main_service_function() -> pd.DataFrame:
```
2. Функция определения повышенного кешбэка:
```
def increased_cashback(df_service: pd.DataFrame, year: int, month: int) -> dict:
```
3. Функция поиска по ключевому слову:
```
def simple_search(df_service: pd.DataFrame, text_request: str) -> dict:
```
4. Функция поиска транзакций по телефонным номерам:
```
def find_phone_transactions(df_service: pd.DataFrame) -> dict:
```
5. Функция поиска переводов физическим лицам:
```
def find_person_transfers(df_service: pd.DataFrame) -> dict:
```

#### Модуль reports
Содержит функции для страницы 'Отчеты':
1. Функция подготовки DataFrame для отчетов:
```
def main_report_function() -> pd.DataFrame:
```
2. Функция фильтрует DataFrame за последние 3 месяца:
```
def filter_last_3_months(df_report: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
```
3. Функция для фильтрации расходов по категории:
```
def spending_by_category(df_report_date: pd.DataFrame, category: str) -> pd.DataFrame:
```
4. Функция определения средних расходов по дням недели:
```
def spending_by_weekday(df_report_date: pd.DataFrame) -> pd.DataFrame:
```
5. Функция определения расходов в рабочий/выходной день:
```
def spending_by_workday(df_report_date: pd.DataFrame) -> pd.DataFrame:
```
6. Декоратор сохранения отчета в JSON-файл:
```
def report_to_file(filename: Optional[str] = None) -> Callable[[F], F]:
```

### Пакет tests
Содержит модули test_utils, test_views, test_services и test_reports для тестирования соответствующих модулей.
Тесты написаны с использованием фикстур и параметризации, а так же Mock и patch.

### Модуль main
Содержит функции для пользовательского меню:
1. Вспомогательная функция для чисел:
```
def correct_numbers(text: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
```
2. Вспомогательная функция для дат:
```
def correct_date(text: str) -> str:
```
3. Вспомогательная функция для отчетов:
```
def df_report_page() -> pd.DataFrame:
```
4. Функция главного меню:
```
def main_page() -> None:
```
5. Функция меню Вэб-страницы:
```
def web_page() -> None:
```
6. Функция меню Сервисов:
```
def services_page() -> None:
```
7. Функция меню Отчетов:
```
def report_page() -> None:
```

# Установка:
**Клонируйте репозиторий:**
```
https://github.com/ts19830409/coursework_01.git
```
*Проект разработан в рамках курсового проекта*
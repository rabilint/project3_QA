# CLAUDE.md — Інструкції для ШІ-асистента

Цей файл посилається на головний контекст репозиторію в [`AGENTS.md`](AGENTS.md) і дублює ключові команди та інваріанти для інструментів, що зчитують `CLAUDE.md`.

## Швидкий старт і команди

- **Усі автотести (`pytest`):** `pytest` (результати автоматично пишуться в `reports/allure-results`)
- **API-тести:** `pytest -m api`
- **UI-тести (Selenium Headless Chrome):** `pytest -m ui`
- **BDD-тести (`behave`):** `behave`
- **Звіт Allure:** `allure generate reports/allure-results -o reports/allure-report --clean`
- **Перевірка лінтером та антипатернів:** `python .claude/hooks/lint_and_check.py --files tests/ pages/`
- **Перевірка секретів:** `python .claude/hooks/block_secrets.py --files tests/ pages/`

## Обов’язкові стандарти (з `.claude/rules/`)

1. **UI-тести (`pages/**/*.py`, `tests/ui/**/*.py`):**
   - Тільки Page Object Model (`BasePage` -> конкретні сторінки).
   - Пріоритет локаторів: `[data-test="..."]` / `id` -> CSS -> стислий відносний XPath. Абсолютний XPath (`/html/body/...`) заборонений.
   - `time.sleep()` суворо заборонено — лише `WebDriverWait`.
2. **API-тести (`tests/api/**/*.py`):**
   - Використовуйте `requests.Session` із явним `timeout`.
   - Перевіряйте статус-код, заголовки/контракт і тіло JSON.
   - Ізолюйте тестові дані; читайте облікові дані з `os.getenv(...)`.
3. **Логування та Allure (`tests/**/*.py`, `pages/**/*.py`, `features/**/*.py`):**
   - Декорувати кроки через `@allure.step(...)`, тести через `@allure.feature` / `@allure.story` / `@allure.severity`.
   - Використовувати `utils.logger.get_logger(__name__)`, без `print()`.
   - Дотримуватись іменування `test_<functionality>_<condition>_<expected_result>`.

Повну документацію архітектури див. у [`AGENTS.md`](AGENTS.md) та [`README.md`](README.md).

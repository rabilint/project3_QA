# AGENTS.md — Контекст AI-Native QA репозиторію

Цей файл визначає архітектуру проєкту, команди запуску, стек технологій і глобальні стандарти розробки автотестів для ШІ-агента.

## 1. Структура репозиторію

```text
project3/
├── AGENTS.md / CLAUDE.md       # Глобальний контекст і стандарти репозиторію
├── .mcp.json                   # Конфігурація MCP-серверів (без секретів)
├── .claude/
│   ├── settings.json           # Права та детерміновані хуки (PreToolUse, PostToolUse, Stop)
│   ├── rules/                  # Контекстні правила (UI, API, Reporting/Logging)
│   ├── skills/                 # Спеціалізовані QA-скіли (test-design, failure-triage, bdd-gherkin)
│   ├── commands/               # Кастомні слеш-команди (/gen-test, /review-qa, /analyze-fail)
│   ├── agents/                 # Субагенти (qa-reviewer, test-writer)
│   └── hooks/                  # Python/Shell-скрипти хуків
├── app/                        # Локальний FastAPI Demo Shop (System Under Test)
├── pages/                      # Page Object Model (BasePage, LoginPage, InventoryPage)
├── tests/
│   ├── conftest.py             # Фікстури (base_url, api_session, driver, Allure screenshots)
│   ├── api/                    # API-тести (requests)
│   └── ui/                     # UI-тести (Selenium 4 + POM)
├── features/                   # BDD-сценарії Gherkin + кроки behave
├── utils/                      # Спільні утиліти (структурований logger)
├── .github/workflows/          # GitHub Actions CI/CD пайплайн
├── Dockerfile                  # Контейнерний запуск тестів і хуків
├── AI_WORKFLOW_DEMO.md         # Підтвердження роботи ШІ-системи (логи, приклади)
└── README.md                   # Інструкція із запуску та опис архітектури
```

## 2. Стек технологій

- **Мова:** Python 3.11+
- **Тестові фреймворки:** `pytest` (API та UI), `behave` (BDD Gherkin)
- **UI-автоматизація:** `selenium` 4.x (Headless Chrome, Page Object Model, `WebDriverWait`)
- **API-автоматизація:** `requests` (`requests.Session`)
- **Звітність і логування:** `allure-pytest`, `allure-behave`, стандартний `logging` (`utils.logger.get_logger`)
- **System Under Test (SUT):** Вбудований `FastAPI` + `uvicorn` сервер у `app/server.py`
- **Контроль якості та запобіжники:** `ruff` / AST-лінтер, Python-хуки (`PreToolUse`, `PostToolUse`, `Stop`), Git `pre-commit`

## 3. Команди запуску тестів, звітів і перевірок

```bash
# Запуск усіх тестів pytest (API + UI) зі збором результатів Allure
pytest

# Вибірковий запуск за маркерами
pytest -m api
pytest -m ui
pytest -m smoke

# Запуск BDD-сценаріїв behave
behave --no-capture
behave --dry-run --no-summary

# Генерація та відкриття Allure-звіту
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report

# Ручний запуск детермінованих хуків якості та безпеки
python .claude/hooks/block_secrets.py --files tests/ pages/
python .claude/hooks/lint_and_check.py --files tests/ pages/
python .claude/hooks/verify_tests.py --all
```

## 4. Глобальні обмеження (обов’язкові)

1. **Жодних секретів у коді:** API-ключі, токени, паролі й облікові дані не повинні зберігатися в коді або `.mcp.json` як відкриті літерали — використовуйте змінні оточення (`os.getenv(...)`).
2. **Жодного `time.sleep()` в UI-тестах та Page Objects:** використовуйте лише явні очікування (`WebDriverWait` + `expected_conditions`).
3. **Обов’язковий Page Object Model:** у `tests/ui/` заборонено прямі виклики `driver.find_element(...)`.
4. **Ізоляція тестів:** тести не повинні залежати від порядку виконання чи стану попередніх тестів.
5. **Обов’язкова звітність та логування:** використовуйте `@allure.feature`, `@allure.story`, `@allure.step` та `get_logger(__name__)`; не використовуйте `print()`.
6. **Верифікація перед завершенням:** зміна тестового коду вважається завершеною лише після успішного проходження `lint_and_check.py` і `pytest` / `behave`.

## 5. Контекстні правила, скіли, команди та субагенти

- Детальні правила за типом файлів: `.claude/rules/`
- Модульні QA-скіли: `.claude/skills/` (`test-design`, `failure-triage`, `bdd-gherkin`)
- Повторно використовувані слеш-команди: `.claude/commands/` (`/gen-test`, `/review-qa`, `/analyze-fail`)
- Спеціалізовані субагенти: `.claude/agents/` (`qa-reviewer`, `test-writer`)

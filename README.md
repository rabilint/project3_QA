# Проєкт №3 — AI-Native QA Repository (`project3`)

Вбудована ШІ-система безпосередньо в тестовому репозиторії (AI-Native QA), що поєднує контекстні правила для агента, спеціалізовані QA-скіли, слеш-команди, детерміновані хуки безпеки та якості, субагентів, конфігурацію MCP, CI/CD та реальні автотести (API, Selenium UI POM, Behave BDD) зі звітністю Allure.

---

## Архітектура системи

```mermaid
flowchart TD
    Dev["QA / AI Agent"] --> Ctx["CLAUDE.md & AGENTS.md"]
    Ctx --> Rules[".claude/rules/\n(UI POM / API / Reporting)"]
    Dev --> Cmds[".claude/commands/\n(/gen-test, /review-qa, /analyze-fail)"]
    Cmds --> Skills[".claude/skills/\n(test-design, failure-triage, bdd-gherkin)"]
    Cmds --> Agents[".claude/agents/\n(qa-reviewer [read-only], test-writer)"]
    Dev --> Hooks{"Детерміновані хуки\n.claude/settings.json"}
    Hooks -->|PreToolUse| Sec["block_secrets.py"]
    Hooks -->|PostToolUse| Lint["lint_and_check.py"]
    Hooks -->|Stop / pre-commit| Ver["verify_tests.py\n(pytest + behave dry-run)"]
    Ver --> SUT["FastAPI Demo Shop (app/server.py)"]
    SUT --> Reports["Allure Report + test_execution.log"]
```

---

## Відповідність вимогам Проєкту №3

| Розділ | Вимога | Реалізовані файли |
|---|---|---|
| **2.1 Контекст і правила** | Кореневий контекст репозиторію | [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md) |
| **2.1 Контекст і правила** | Мінімум 3 контекстні правила (`paths:`) | [`.claude/rules/ui-selenium-pom.md`](.claude/rules/ui-selenium-pom.md), [`.claude/rules/api-requests.md`](.claude/rules/api-requests.md), [`.claude/rules/reporting-logging.md`](.claude/rules/reporting-logging.md) |
| **2.2 Скіли** | Test Design, Failure Triage, BDD Gherkin | [`.claude/skills/test-design/SKILL.md`](.claude/skills/test-design/SKILL.md), [`.claude/skills/failure-triage/SKILL.md`](.claude/skills/failure-triage/SKILL.md), [`.claude/skills/bdd-gherkin/SKILL.md`](.claude/skills/bdd-gherkin/SKILL.md) |
| **2.3 Кастомні команди** | `/gen-test`, `/review-qa`, `/analyze-fail` | [`.claude/commands/gen-test.md`](.claude/commands/gen-test.md), [`.claude/commands/review-qa.md`](.claude/commands/review-qa.md), [`.claude/commands/analyze-fail.md`](.claude/commands/analyze-fail.md) |
| **2.4 Хуки та запобіжники** | `PreToolUse`, `PostToolUse`, `Stop` + Git `pre-commit` | [`.claude/settings.json`](.claude/settings.json), [`.claude/hooks/block_secrets.py`](.claude/hooks/block_secrets.py), [`.claude/hooks/lint_and_check.py`](.claude/hooks/lint_and_check.py), [`.claude/hooks/verify_tests.py`](.claude/hooks/verify_tests.py), [`.claude/hooks/run_affected_tests.sh`](.claude/hooks/run_affected_tests.sh), [`.githooks/pre-commit`](.githooks/pre-commit) |
| **2.5 Субагенти / MCP / CI** | Read-only + Writer субагенти, MCP, CI/CD + Docker | [`.claude/agents/qa-reviewer.md`](.claude/agents/qa-reviewer.md), [`.claude/agents/test-writer.md`](.claude/agents/test-writer.md), [`.mcp.json`](.mcp.json), [`.github/workflows/qa-ai-ci.yml`](.github/workflows/qa-ai-ci.yml), [`Dockerfile`](Dockerfile) |
| **2.6 Практична демонстрація** | Реальні автотести + Proof of Work | [`pages/`](pages/), [`tests/`](tests/), [`features/`](features/), [`AI_WORKFLOW_DEMO.md`](AI_WORKFLOW_DEMO.md) |

---

## Встановлення та запуск

### 1. Встановлення залежностей
```bash
pip install -r requirements.txt
git config core.hooksPath .githooks
```

### 2. Запуск автотестів (`pytest` + Allure)
Фікстура `base_url` у [`tests/conftest.py`](tests/conftest.py) автоматично підіймає локальний FastAPI-додаток [`app/server.py`](app/server.py) на вільному порту, тому додаткові сервери запускати не потрібно:

```bash
# Повний прогін (API + UI Selenium у headless Chrome)
pytest

# Тільки API або тільки UI тести
pytest -m api
pytest -m ui
```

### 3. Запуск BDD-тестів (`behave`)
```bash
behave --no-capture
```

### 4. Генерація звіту Allure
```bash
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

### 5. Ручна перевірка детермінованих хуків
```bash
python .claude/hooks/block_secrets.py --files tests/ pages/ features/ app/
python .claude/hooks/lint_and_check.py --files tests/ pages/ features/
python .claude/hooks/verify_tests.py --all
```

### 6. Запуск у Docker
```bash
docker build -t qa-ai-project .
docker run --rm qa-ai-project
```

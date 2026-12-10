---
description: Генерує API, UI (POM) або BDD (Gherkin) автотести для заданої вимоги з параметризацією, Allure та дотриманням усіх правил проєкту.
argument-hint: <вимога або ендпоінт/сторінка>
---

# Команда: `/gen-test`

Виконай генерацію автотестів для аргументу: `$ARGUMENTS`.

## Кроки виконання
1. **Визнач тип тестів:**
   - Якщо `$ARGUMENTS` стосується HTTP/REST ендпоінту — прочитай `.claude/rules/api-requests.md` і пиши тест у `tests/api/`.
   - Якщо стосується веб-сторінки/інтерфейсу — прочитай `.claude/rules/ui-selenium-pom.md`, перевір існуючі класи у `pages/` (за потреби розшир або створи Page Object від `BasePage`) і пиши тест у `tests/ui/`.
   - Якщо явно вказано BDD / Gherkin — активуй `.claude/skills/bdd-gherkin/SKILL.md` і створюй файли у `features/`.
2. **Застосуй тест-дизайн:**
   - Застосуй логіку `.claude/skills/test-design/SKILL.md` (EP, BVA, Decision Table), щоб обов’язково охопити позитивні, граничні та негативні сценарії.
   - Об’єднай однорідні варіації через `@pytest.mark.parametrize` (або `Scenario Outline` для BDD).
3. **Дотримайся стандартів якості та звітності (`.claude/rules/reporting-logging.md`):**
   - Іменування: `test_<functionality>_<condition>_<expected_result>`.
   - Додай `@allure.feature`, `@allure.story`, `@allure.severity` та `@allure.step`.
   - Використовуй `get_logger(__name__)` замість `print()`, `WebDriverWait` замість `time.sleep()`, `os.getenv(...)` замість хардкоду секретів.
4. **Запусти перевірку:**
   - Виконай `python .claude/hooks/lint_and_check.py --files <створені_файли>`.
   - Запусти створені тести через `pytest <шлях>` (або `behave`) і переконайся, що всі тести проходять.

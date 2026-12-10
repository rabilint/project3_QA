---
paths:
  - "tests/**/*.py"
  - "pages/**/*.py"
  - "features/**/*.py"
  - "conftest.py"
---

# Правила логування, Allure та стандартів pytest

## 1. Іменування та структура тестів

- Назва кожного тесту має відповідати шаблону:
  `test_<functionality>_<condition>_<expected_result>`
  Приклад: `test_create_order_save20_below_threshold_returns_400`.
- Маркуйте тести через `@pytest.mark.api` або `@pytest.mark.ui` (і додатково `@pytest.mark.smoke` / `@pytest.mark.regression`).
- Дотримуйтесь патерну **Arrange — Act — Assert (AAA)** у тілі тесту.

## 2. Allure-розмітка

- Кожен тестовий файл або клас/функція повинні мати `@allure.feature(...)` та `@allure.story(...)`.
- Указуйте критичність тесту через `@allure.severity(allure.severity_level.CRITICAL | NORMAL | MINOR)`.
- Усі ключові кроки в Page Objects і тестових хелперах обгортайте декоратором `@allure.step("Опис кроку: {arg}")`.
- При падінні UI-тестів обов’язково прикріплюйте скріншот через `allure.attach(..., attachment_type=allure.attachment_type.PNG)`.

## 3. Логування (`logging`)

- **ЗАБОРОНЕНО** використовувати `print()` у тестах, Page Objects та step-файлах.
- Ініціалізуйте логер у кожному модулі через `logger = get_logger(__name__)` із `utils.logger`.
- Коректно застосовуйте рівні логування:
  - `DEBUG`: деталі payload, знайдені локатори, проміжні значення.
  - `INFO`: початок/завершення сценарію, основні кроки користувача або HTTP-запити.
  - `WARNING`: неочікувана некритична поведінка, ретраї.
  - `ERROR`: збої, винятки, падіння перевірок.

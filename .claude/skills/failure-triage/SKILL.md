---
name: failure-triage
description: Аналізує логи падінь pytest, behave або Allure-звіти, класифікує першопричину та генерує баг-репорт у форматі Jira або план виправлення автотесту.
---

# Skill: Failure Triage & Bug Report

## Коли активувати
Активуйте цей скіл, коли тест або прогін CI впав і надано стектрейс `pytest`/`behave`, лог `reports/test_execution.log` або JSON-файл із `reports/allure-results/`.

## Вхідні дані
- Текст падіння (pytest traceback / behave log) або шлях до файлу Allure JSON.
- (Опційно) Контекст коду тесту, Page Object або сервісу SUT (`app/server.py`).

## Послідовність дій
1. **Вилучення фактів:** визначте назву тесту, точну дію, на якій стався збій, тип винятку (`AssertionError`, `TimeoutException`, `ConnectionError`, `HTTPError` тощо), фактичне і очікуване значення.
2. **Зіставлення з кодом:** прочитайте тест, Page Object і логіку SUT (`app/server.py`), якщо вона доступна, щоб відокремити поведінку продукту від логіки тесту.
3. **Класифікація першопричини (обов’язково оберіть одну категорію):**
   - **Product Defect (Дефект продукту):** тест валідний і відповідає вимозі, але SUT повертає неправильний статус-код, невірні розрахунки або зламаний UI.
   - **Test Automation Issue (Проблема автотесту):** застарілий локатор, помилковий `expected`, відсутність `WebDriverWait`, залежність стану між тестами.
   - **Flaky Environment (Нестабільне середовище):** таймаут мережі, порт зайнятий, процес SUT не піднявся, тимчасове перевантаження браузера.
4. **Формування результату:**
   - Якщо це **Product Defect** — сформуйте повний баг-репорт у форматі **Jira**.
   - Якщо це **Test Automation Issue** або **Flaky Environment** — зафіксуйте діагноз за шаблоном і надайте конкретне виправлення коду/фікстури.

## Шаблон результату (Jira Bug Report)

```markdown
### [BUG] <Короткий і точний Summary: Що? Де? За яких умов?>

- **Classification:** Product Defect | Test Automation Issue | Flaky Environment
- **Severity:** Blocker | Critical | Major | Minor
- **Priority:** High | Medium | Low
- **Environment:** Python 3.14, pytest / Selenium / FastAPI Demo Shop

**Preconditions:**
1. ...

**Steps to Reproduce:**
1. ...
2. ...

**Actual Result:**
...

**Expected Result:**
...

**Evidence / Stack Trace:**
```text
<релевантний фрагмент трейсбеку / логу>
```

**Suggested Fix / Next Action:**
...
```

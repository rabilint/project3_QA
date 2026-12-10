# Демонстрація роботи AI-Native QA системи (Proof of Work)

Цей документ містить зафіксовані результати роботи кастомних команд, спеціалізованих скілів, детермінованих хуків і реальних автотестів у цьому репозиторії.

---

## Демонстрація 1: Виклик кастомної команди `/gen-test` та результат роботи

### Вхідна команда
```text
/gen-test POST /api/orders (перевірка меж кількості 1..99 та промокодів SAVE10, SAVE20 від 100.00)
```

### Як спрацював процес
1. Команда `.claude/commands/gen-test.md` визначила тип тесту (**API**) і завантажила контекстне правило `.claude/rules/api-requests.md` та `.claude/rules/reporting-logging.md`.
2. Було застосовано техніки тест-дизайну (EP, BVA, Decision Table) і сформовано параметризований файл [`tests/api/test_orders_api.py`](tests/api/test_orders_api.py) із:
   - фікстурою `api_session` (`requests.Session`) і `timeout=5`;
   - `@allure.feature`, `@allure.story`, `@allure.severity`, `@allure.step`;
   - логуванням через `utils.logger.get_logger(__name__)`;
   - 9 параметризованими кейсами через `@pytest.mark.parametrize`.

### Реальний вивід запуску `pytest` (фрагмент)
```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.1.1, pluggy-1.6.0 -- C:\Python314\python.exe
rootdir: C:\Users\Rabil\Desktop\унік\3к\QA\project3
configfile: pytest.ini
collecting ... collected 26 items

tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[3-1-None-201-30.0] PASSED [  3%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[3-99-None-201-2970.0] PASSED [  7%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[2-2-SAVE10-201-81.0] PASSED [ 11%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[1-1-SAVE20-201-96.0] PASSED [ 15%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[3-3-SAVE20-400-None] PASSED [ 19%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[1-1-EXPIRED50-400-None] PASSED [ 23%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[1-0-None-422-None] PASSED [ 26%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[1-100-None-422-None] PASSED [ 30%]
tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[999-1-None-404-None] PASSED [ 34%]
...
============================= 26 passed in 27.91s =============================
```

Додатково BDD-сценарій [`features/orders_and_promos.feature`](features/orders_and_promos.feature) успішно виконано через `behave`:
```text
1 feature passed, 0 failed, 0 skipped
6 scenarios passed, 0 failed, 0 skipped
24 steps passed, 0 failed, 0 skipped
Took 0min 0.033s
```

---

## Демонстрація 2: Спрацювання детермінованих хуків (Guardrails)

### 2.1. Захисний хук `PreToolUse` (`block_secrets.py`) — блокування секретів і небезпечних команд

**Сценарій А — спроба записати захардкоджений API-ключ у `tests/api/test_bad.py`:**
```powershell
'{"tool_name":"Write","tool_input":{"file_path":"tests/api/test_bad.py","content":"API_KEY = \"sk-proj-fake1234567890abcdef\""}}' | python .claude/hooks/block_secrets.py
```
**Зафіксований вивід (`EXIT=2` — операцію заблоковано):**
```text
[SECURITY BLOCK] tests/api/test_bad.py:1 -> OpenAI / API key (sk-...)
[SECURITY BLOCK] tests/api/test_bad.py:1 -> Hardcoded credential assignment
Hint: Use os.getenv(...) for credentials or remove destructive flags.
```

**Сценарій Б — спроба виконати небезпечну команду `rm -rf /`:**
```powershell
python .claude/hooks/block_secrets.py --command "rm -rf /"
```
**Зафіксований вивід (`EXIT=2` — команду заблоковано):**
```text
[SECURITY BLOCK] Dangerous command detected: Recursive force delete on root/home
```

**Перевірка на чистому репозиторії (`EXIT=0`):**
```text
[block_secrets] OK: No secrets or dangerous commands detected.
```

### 2.2. Хук якості коду `PostToolUse` (`lint_and_check.py`) — виявлення QA-антипатернів

На тимчасовому тестовому файлі `tests/ui/_tmp_bad_ui.py` із `time.sleep(2)`, `print('debug')`, прямим `driver.find_element(...)`, абсолютним XPath `/html/body/div[1]/button` та без `assert`:
```powershell
python .claude/hooks/lint_and_check.py --files tests/ui/_tmp_bad_ui.py
```
**Зафіксований вивід (`EXIT=2` — правку відхилено):**
```text
[QA ANTIPATTERN] tests/ui/_tmp_bad_ui.py:3 -> Brittle absolute XPath (/html/body/...) is forbidden.
[QA ANTIPATTERN] tests/ui/_tmp_bad_ui.py:2 -> Test 'test_bad_ui' has no assert or pytest.raises.
[QA ANTIPATTERN] tests/ui/_tmp_bad_ui.py:4 -> time.sleep() is forbidden in UI tests and Page Objects; use WebDriverWait.
[QA ANTIPATTERN] tests/ui/_tmp_bad_ui.py:5 -> print() is forbidden; use get_logger(__name__).
[QA ANTIPATTERN] tests/ui/_tmp_bad_ui.py:3 -> Direct find_element() in tests/ui/ violates Page Object Model.
```

**Перевірка робочого коду репозиторію (`EXIT=0`):**
```powershell
python .claude/hooks/lint_and_check.py --files tests/ pages/ features/
```
```text
[lint_and_check] OK: 12 Python file(s) passed QA & lint checks.
```

### 2.3. Хук верифікації `Stop` (`verify_tests.py --all`)

```powershell
python .claude/hooks/verify_tests.py --all
```
**Зафіксований вивід (`EXIT=0`):**
```text
[verify_tests] Running pytest on: tests
...
============================= 26 passed in 27.91s =============================
[verify_tests] Checking behave .feature syntax (--dry-run)...
[verify_tests] OK: All verification checks passed.
```

Також сформовано звіт Allure:
```text
allure generate reports/allure-results -o reports/allure-report --clean
Report successfully generated to reports\allure-report
```

---

## Демонстрація 3: Результат роботи скілу `test-design`

Скіл `.claude/skills/test-design/SKILL.md` застосовано до вимог ендпоінта `POST /api/orders`.

### 1. Класи еквівалентності (EP) та граничні значення (BVA)
| Параметр | Валідний клас | Невалідний клас | Граничні значення (BVA) |
|---|---|---|---|
| `quantity` | Цілі числа `[1..99]` | `<= 0`, `>= 100`, нецілі | `0`, `1`, `2`, `98`, `99`, `100` |
| `product_id` | Існуючий ID (`1..4`) | Неіснуючий ID (`999`, `<= 0`) | `1`, `4`, `999` |
| `promo_code` | `None`, `SAVE10`, `SAVE20` (за умови `subtotal >= 100`) | Будь-який інший рядок (`EXPIRED50`) | `subtotal = 90.0` (нижче порогу `SAVE20`), `subtotal = 120.0` |

### 2. Таблиця рішень (Decision Table) для промокодів
| Умова / Дія | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| `promo_code` задано? | Ні | `SAVE10` | `SAVE20` | `SAVE20` | Інший |
| `subtotal >= 100.00`? | — | — | Так | Ні | — |
| Очікуваний HTTP-статус | `201` | `201` | `201` | `400` | `400` |
| Розмір знижки | `0%` | `10%` | `20%` | Помилка | Помилка |

### 3. Сформовані тест-кейси (вибірка)
| ID | Назва | Передумови | Кроки та тестові дані | Очікуваний результат | Техніка | Пріоритет |
|---|---|---|---|---|---|---|
| TC-001 | Створення замовлення з мін. кількістю | Товар `id=3` (`$30`) існує | `POST /api/orders` `{product_id: 3, quantity: 1}` | `201`, `total == 30.0` | BVA | High |
| TC-002 | Створення замовлення з макс. кількістю | Товар `id=3` (`$30`) існує | `POST /api/orders` `{product_id: 3, quantity: 99}` | `201`, `total == 2970.0` | BVA | High |
| TC-003 | Застосування `SAVE20` при `subtotal >= 100` | Товар `id=1` (`$120`) існує | `POST /api/orders` `{product_id: 1, quantity: 1, promo_code: "SAVE20"}` | `201`, `total == 96.0` | Decision Table | High |
| TC-004 | Відхилення `SAVE20` при `subtotal < 100` | Товар `id=3` (`$30`) існує | `POST /api/orders` `{product_id: 3, quantity: 3, promo_code: "SAVE20"}` | `400`, повідомлення про поріг `100.00` | Decision Table | High |
| TC-005 | Кількість нижче мінімальної межі (`0`) | Товар `id=1` існує | `POST /api/orders` `{product_id: 1, quantity: 0}` | `422`, `detail` у відповіді | BVA / EP | High |
| TC-006 | Кількість вище максимальної межі (`100`) | Товар `id=1` існує | `POST /api/orders` `{product_id: 1, quantity: 100}` | `422`, `detail` у відповіді | BVA / EP | Medium |

---

## Демонстрація 4: Результат роботи скілу `failure-triage` / команди `/analyze-fail`

### Вхідний лог падіння (симуляція регресії промокоду `SAVE20`)
```text
FAILED tests/api/test_orders_api.py::test_create_order_quantity_and_promo_rules[3-3-SAVE20-400-None]
> assert response.status_code == expected_status
E AssertionError: assert 201 == 400
E  + where 201 = <Response [201]>.status_code
```

### Результат аналізу та Jira Bug Report
```markdown
### [BUG] POST /api/orders applies SAVE20 promo code when order subtotal is below 100.00

- **Classification:** Product Defect
- **Severity:** Major
- **Priority:** High
- **Environment:** Python 3.14, pytest 9.1.1, FastAPI Demo Shop (`app/server.py`)

**Preconditions:**
1. Demo Shop API (`app/server.py`) запущений.
2. У каталозі присутній товар `id=3` (`USB-C Hub`) із ціною `30.00`.

**Steps to Reproduce:**
1. Надіслати `POST /api/orders` із тілом `{"product_id": 3, "quantity": 3, "promo_code": "SAVE20"}` (проміжна сума = `90.00`).
2. Перевірити статус-код та тіло відповіді.

**Actual Result:**
Сервер повертає `201 Created` і застосовує знижку 20% навіть за суми `90.00 < 100.00`.

**Expected Result:**
Згідно з бізнес-правилом `SAVE20`, сервер має повертати `400 Bad Request` із деталізацією `"SAVE20 requires subtotal of at least 100.00"`.

**Evidence / Stack Trace:**
assert response.status_code == 400 -> AssertionError: assert 201 == 400

**Suggested Fix / Next Action:**
Перевірити умову `if subtotal < 100.0:` у функції `create_order` в `app/server.py`.
```

---

## Демонстрація 5: Аудит за командою `/review-qa`

| Рівень | Проблемний фрагмент (до рев’ю) | Виявлені антипатерни | Виправлення згідно `.claude/rules/` |
|---|---|---|---|
| **Critical** | `time.sleep(2)` у UI-тесті | Порушення `ui-selenium-pom.md` (недетерміновані очікування) | Замінено на `WebDriverWait` у `BasePage` |
| **Critical** | `driver.find_element('xpath', '/html/body/div[1]/button')` | Прямий доступ до DOM у `tests/ui/` + крихкий абсолютний XPath | Винесено у `InventoryPage` з `[data-test="add-to-cart-..."]` |
| **Critical** | Відсутній `assert` у `test_bad_ui` | Тест завжди зелений незалежно від багів | Додано явні перевірки (`assert inventory_page.get_cart_count() == 2`) |
| **Major** | `API_KEY = "sk-proj-..."` | Секрет у відкритому вигляді (`api-requests.md`) | Зчитування через `os.getenv(...)` |
| **Minor** | `print("debug")` | Порушення `reporting-logging.md` | Використання `get_logger(__name__)` та `@allure.step` |

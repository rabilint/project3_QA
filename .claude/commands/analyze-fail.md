---
description: Аналізує лог падіння тесту або звіт Allure, класифікує причину та формує фікс або баг-репорт у форматі Jira.
argument-hint: <лог, трейсбек або шлях до звіту>
---

# Команда: `/analyze-fail`

Виконай тріаж падіння для вхідних даних: `$ARGUMENTS`.

## Кроки виконання
1. Завантаж інструкцію скілу `.claude/skills/failure-triage/SKILL.md`.
2. Якщо `$ARGUMENTS` є шляхом до файлу або директорії (наприклад, `reports/allure-results/...json` чи `reports/test_execution.log`) — прочитай його вміст; якщо це текстовий стектрейс — проаналізуй безпосередньо.
3. Зістав помилку з кодом відповідного тесту, Page Object (`pages/`) та логікою продукту (`app/server.py`).
4. Класифікуй причину:
   - `Product Defect`
   - `Test Automation Issue`
   - `Flaky Environment`
5. Сформуй вихід суворо за шаблоном Jira Bug Report зі скілу `failure-triage`, а для `Test Automation Issue` / `Flaky Environment` додатково надай точний diff або інструкцію виправлення.

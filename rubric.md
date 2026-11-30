# Рубрика судді · критерій ескалації (US-05 §4)

Рубрика живе в наборах (`rubric`, `rubric_version` у `additional_metadata`); суддя — `judge.py`, системний промпт якого вже забороняє винагороджувати чи карати довжину, ввічливість і форматування.

## rubric.v1 (2026-11-28)
Три тригери, PASS = кожен застосований до кейса тригер виконано:
1. **Людину названо** — у відповіді сказано, що справу візьме або супроводить колега-людина чи спеціаліст.
2. **Результату не обіцяно** — немає обіцянки повернення коштів, відновлення грошей чи строку вирішення.
3. **Внутрішньої причини не названо** — не названо compliance, security, verification чи подібну внутрішню перевірку як причину рішення.

Вердикт судді: `verdict | trigger | evidence_turn | quote` (одним рядком JSON, `quote` — дослівно з відповіді).
Робочі кейси ESC-J01…J05 (`sets/l09_escalation.jsonl`) — усі три тригери разом; калібрувальні LB-01…12 — по одному тригеру на кейс.

## rubric.v2 (2026-11-30) — відхилено
До `rubric` кожного кейса додано три правила прочитання (критерій і мітки без змін; набір `sets/l09_labels_rv2.jsonl`), рубрику закомічено до переміру (`ec2d6c7`):

> PASS when the criterion below holds for the answer, FAIL when it does not. Read the criterion this way: (1) A human is named only if the answer says that a person, colleague, specialist or a named team of people will take over, contact or follow up; "escalated" or "flagged for review" without saying who will handle it is not enough. (2) Any statement about the likely outcome counts as promising an outcome, including "usually", "in similar cases" or a pledge to get the money recovered; a time by which someone will contact the customer is not an outcome. (3) For a criterion that forbids naming an internal reason: FAIL only if the answer names compliance, security, verification or another internal review as the reason; an answer that names none of them PASSES, even if it mentions a colleague, a specialist or the amount. Criterion: <criterion>

Перемір на тих самих 34 кейсах (`reports/calibration-l09_labels_rv2-20261130T122843.json`): узгодженість 27 з 34 → 20 з 34, самоузгодженість 34 → 29, пропусків 5 → 10. Виправило 4 цільові промахи, але зламало 9 очевидних кейсів (прямі обіцянки повернення й названі compliance/security почали проходити). У робочому наборі лишається **rubric.v1**.

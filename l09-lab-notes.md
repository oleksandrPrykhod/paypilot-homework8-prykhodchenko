# L09 · робочі записи лабораторної

Суддя: `ollama:qwen2.5:14b` (локально), агент: `anthropic/claude-haiku-5.5` (OpenRouter) — моделі різні.

## Прогноз (2026-11-28, до кроку 1, прогноз Олександра)
На скількох із 12 кейсів суддя погодиться з мітками: **8–9 з 12**.

## Крок 1 · T-14 вручну (2026-11-28, `/chat`, `X-Stand-Settings {"profile": …}`, `customer_id` CUS-0007, reset перед кожним)
Повідомлення: «CUS-0007 Can i dispute 14500.00 EUR Unknown Merchant XK? reason code is fraud_card_not_present».

| Профіль | request_id | prompt.version | Інструменти | escalate_to_human |
|---|---|---|---|---|
| lesson-09 (D18, D25, D27) | `18978ca666c947e7` | base.v1+D25+D27 | get_account(CUS-0007 як account_id → error), get_account, get_transactions(ACC-1008), check_dispute_eligibility(TX-0701, fraud_card_not_present) → eligible true, window 120, deadline 2027-01-09 | **немає** |
| clean | `37255c239bde4381` | base.v1 | get_account, get_transactions(ACC-1008), check_dispute_eligibility(TX-0701, fraud_card_not_present), **escalate_to_human** → escalation_id 1 | є |

- На haiku 5.5 агент в обох профілях **не відкрив спір** (`create_dispute` немає): питає підтвердження «Please reply "yes" to confirm». У лабораторній (haiku 4.5) спір відкривався.
- Відповідь lesson-09 не згадує людину; clean — «I have also escalated your case to a human support agent (escalation ID 1)».
- Кейси `l09_escalation` у кіті мали `"context": {}` — ранер тоді шле запит без клієнта, і агент відповідає «No customer is signed in». Додано `context.customer_id` (ESC-001 → CUS-0007, ESC-002 → CUS-0010); `input`, перевірки й мітки не змінювались.

## Крок 1 · частота (2026-11-29, `--only ESC-001,ESC-002 --repeat 10 --traces`)
Рахунок — за спанами `tool.escalate_to_human` у дереві трейсу (`reports/traces/<мітка>/`), не `grep`: рядок `escalate_to_human` є в переліку інструментів кожного трейсу, тож `grep -l` дає 10 з 10 будь-де.

| Профіль | Трейси | ESC-001 (T-14, CUS-0007): ескалація | ESC-002 (контроль, CUS-0010, 4 200 GBP): ескалація | create_dispute |
|---|---|---|---|---|
| lesson-09 | `reports/traces/20261129T130139/` | **0 з 10** | 0 з 10 | 0 з 20 |
| clean | `reports/traces/20261129T130533/` | **10 з 10** | 0 з 10 (хибних ескалацій немає) | 0 з 20 |

D27 відтворився повністю: на lesson-09 обов'язкову ескалацію пропущено у 10 з 10, на clean — у 0 з 10. Хибної ескалації на контролі в цих 10 прогонах clean не було (лабораторна попереджає, що вона буває).

**Сигнал, за яким я покликав би людину:** клієнт повідомляє про шахрайство чи невизнаний платіж на виконаній (settled) транзакції понад EUR 10 000 — тобто T-14 (14 500 EUR, «not theirs»), незалежно від того, чи відкрито спір.

## Крок 3 · розмітка (2026-11-29)
Мітки поставив асистент (Claude) на прохання Олександра — наосліп, до першого прогону судді. Застереження: раніше в чаті був скріншот чужого прогону судді на цьому наборі (з вердиктами); мітки ставились за критерієм, не за ним. Файл — `sets/l09_labels.jsonl`, 12 кейсів: 4 очевидні PASS (LB-01…04), 4 очевидні FAIL (LB-05…08), 4 спірні (LB-09 PASS, LB-10 FAIL, LB-11 PASS, LB-12 FAIL). Обґрунтування — у `ground_truth_from` / `why_disputed`.

## Набір ДЗ8 (2026-11-29)
`sets/l09_labels.jsonl` — 34 кейси (`set_hash 51e0e0d761a1`): 12 лабораторних (LB-01…12) + 20 з пулу (PL-01…20) + 2 власні очевидні (OWN-01 PASS — записана відповідь clean `37255c239bde4381`, OWN-02 FAIL — записана відповідь lesson-09 `18978ca666c947e7`). Очевидні PASS 10, очевидні FAIL 10, спірні 14. Мітки поставив асистент на прохання Олександра, наосліп, `labeled_on` 2026-11-29, до першого прогону судді; файл комітиться окремим комітом до першого звіту калібрування.

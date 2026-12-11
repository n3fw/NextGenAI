# Modified case of the day: openai/gpt-oss-120b withdrawn (TD 3, Step 5)

The fact ([`modified-case-en.md`](modified-case-en.md)): the provider withdrew `openai/gpt-oss-120b`. Every call to this model is refused before any answer (HTTP 404, no value, no token counter, cost 0). The prices of the day and the other models do not change. No network call: everything is recomputed from our traces.

## 1. The new table

[`modified-case-table.csv`](modified-case-table.csv) (Pair A), same columns as the first table; rebuilt by `python td3/build_table.py --modified`. Counts: [`outcomes.csv`](outcomes.csv), case `modified` (`python td3/outcomes.py`). The first table [`configuration-comparison-en.csv`](configuration-comparison-en.csv) is kept as it was at the commit of 15:30.

## 2. The new decision

Same use case as [`decision.md`](decision.md): **figure shown to a customer**, error 200 USD, abstention 2 USD (Lecture 3 example values).

Total cost per question = cost of the calls per question + (wrong / 20) × 200 + (no answer / 20) × 2. Every figure is read in the new table.

| Line | Configuration | Calls per question (USD, API-equivalent) | Wrong | No answer | Errors + abstentions (USD) | **Total per question (USD)** |
|---|---|---|---|---|---|---|
| 1 | gpt-oss-20b alone | 0.00020182 | 2 of 20 | 0 of 20 | 20.00 | **20.00020182** |
| 2 | gpt-oss-120b alone | 0 (20 calls refused, cost 0) | 0 of 20 | 20 of 20 | 2.00 | **2.00000000** |
| 3 | day model alone | N/A (coverage 0/20) | 2 of 20 | 0 of 20 | 20.00 | **N/A** |
| 4 | 2-of-3 quorum of TD 2 | N/A (coverage 19/39, known subtotal 0.0197384) | 0 of 20 | 8 of 20 | 0.80 | **N/A** |
| 5 | 2-of-3 quorum of the day | N/A (coverage 20/40, known subtotal 0.0040363) | 0 of 20 | 4 of 20 | 0.40 | **N/A** |
| 6 | our routing rule (p2), checked by an exact query | 0.00035574 | 0 of 20 | 0 of 20 | 0.00 | **0.00035574** |

Lines 1, 2 and 3 are single models with no check: not admissible for a customer figure, shown for the comparison.

**Recommendation: line 6, our routing rule, with the exact-query check before delivery, unchanged.** It keeps 0 wrong and 0 no answer, and the lowest known total, 0.00035574 USD per question. Line 5 now leaves 4 questions with no answer (0.40 USD per question) and its cost stays N/A.

**Check:** an exact SQL query, written without a model, compares the value before delivery; when they differ, the figure is not delivered and a person answers. In this case the rule calls its next model for every question that went to gpt-oss-120b (qwen3.8-27b on F2, gpt-oss-20b on F1, F2b and F3): the same check applies to these next models.

## 3. The difference explained

| Line | What changes, or why it does not change |
|---|---|
| 1. gpt-oss-20b alone | **No change**: it never calls gpt-oss-120b. 20 calls, 0.00020182 USD per question, 18 right, 2 wrong, 0 no answer. |
| 2. gpt-oss-120b alone | Attempts stay 20, but all 20 become refused calls: access failures 0 → 20, known usage 20 → 0, coverage 20/20 → 0/0. Cost 0.00039060 → 0 USD per question (a call refused before any answer costs 0; HTTP 404 is the proof). Right 19 → 0, wrong 1 → 0, no answer 0 → 20. Total 10.00039060 → 2.00 USD. |
| 3. day model alone | **No change**: it never calls gpt-oss-120b. Still N/A, 18 right, 2 wrong. |
| 4. quorum of TD 2 | Attempts stay 63; access failures 4 → 24 (20 refused calls of gpt-oss-120b, plus the 4 HTTP 429 of qwen); known usage 59 → 39; coverage 39/59 → 19/39; known subtotal 0.0275504 → 0.0197384. The withdrawn member stays in n = 3 and does not vote, so north-mini-code and qwen must agree: right 16 → 12, no answer 4 → 8 (new abstentions C02, C08, C11, C15). Errors + abstentions 0.40 → 0.80 USD. |
| 5. quorum of the day | Attempts stay 60; access failures 0 → 20; known usage 60 → 40; coverage 40/60 → 20/40; known subtotal 0.0118483 → 0.0040363. gpt-oss-20b and the day model must agree: right 20 → 16, no answer 0 → 4 (C02, C11, C18, C19, where one of them is wrong). Errors + abstentions 0 → 0.40 USD. |
| 6. routing rule | Attempts 20 → 35: the 15 questions sent to gpt-oss-120b (C01 to C14, C20) each give 1 refused call (access failures 0 → 15) and 1 call to the next model of the rule (qwen3.8-27b on C02, C08, C09, C11; gpt-oss-20b on the 11 others); the 5 combined questions still go to gpt-oss-20b. Known usage stays 20, coverage 20/20. Cost 0.00033277 → 0.00035574 USD per question (qwen costs more per token). Right 20, wrong 0, no answer 0: unchanged. |

**Does the recommendation change?** No: line 6 stays the configuration that our figures designate, with the same check.

**What the withdrawal costs per question for our use case:** total of the new recommendation − total of the first recommendation = 0.00035574 − 0.00033277 = **0.00002297 USD per question**, all of it in the cost of the calls.

## Limits

- The next models of the rule (qwen3.8-27b 4/4 on F2, gpt-oss-20b 100 % on F1, F2b and F3) were chosen on these same 20 questions: their 20 of 20 here is in-sample, like line 6 in [`decision.md`](decision.md).
- Lines 3 and 5 contain replayed lines of the day model.

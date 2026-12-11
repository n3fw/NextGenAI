# Decision (TD 3, Step 2, Pair B: Lydia CHAIB, Quentin PERRIGAULT)

## Use case

**Figure shown to a customer**: the assistant gives a revenue figure that a customer reads.

| Quantity | Value | Origin |
|---|---|---|
| Cost of an error | 200 USD | example value of Lecture 3, slide "Three use cases, three error costs": a complaint, a refund, a customer who doubts the figures. In a company, the business gives this amount. |
| Cost of an abstention | 2 USD | same slide: a person answers by hand. |

## Figures read in the tables

Counts: [`outcomes.csv`](outcomes.csv) (`python td3/outcomes.py`). Costs of the calls: [`configuration-comparison-en.csv`](configuration-comparison-en.csv) of Pair A (`python td3/build_table.py`), prices of the day of 2026-12-02. The two files give the same counts.

Total cost per question = cost of the calls per question + (wrong / 20) × 200 + (no answer / 20) × 2.

| Line | Configuration | Calls per question (USD, API-equivalent) | Wrong | No answer | Errors + abstentions (USD) | **Total per question (USD)** |
|---|---|---|---|---|---|---|
| 1 | gpt-oss-20b alone | 0.00020182 | 2 of 20 | 0 of 20 | 20.00 | **20.00020182** |
| 2 | gpt-oss-120b alone | 0.00039060 | 1 of 20 | 0 of 20 | 10.00 | **10.00039060** |
| 3 | day model alone | N/A (coverage 0/20) | 2 of 20 | 0 of 20 | 20.00 | **N/A** |
| 4 | 2-of-3 quorum of TD 2 | N/A (coverage 39/59, known subtotal 0.0275504) | 0 of 20 | 4 of 20 | 0.40 | **N/A** |
| 5 | 2-of-3 quorum of the day | N/A (coverage 40/60, known subtotal 0.0118483) | 0 of 20 | 0 of 20 | 0.00 | **N/A** |
| 6 | our routing rule (p2), checked by an exact query | 0.00033277 | 0 of 20 | 0 of 20 | 0.00 | **0.00033277** |

Real spend: 0 USD on every line (free plans), in a separate column of the table; it is never added to the API-equivalent cost.

Lines 3, 4 and 5 have no total: the day model and north-mini-code have no paid route of the exact same model. Their part of errors and abstentions is given.

A single model with no check is not admissible for a customer figure (TD 3, Step 2). Lines 1, 2 and 3 are shown for the comparison only.

## Recommendation

**Line 6: our routing rule of TD 2** (gpt-oss-120b on F1, F2, F2b and F3; gpt-oss-20b on the combinations with age), **with a deterministic check by an exact query before delivery.**

- It gives 0 wrong and 0 no answer out of 20, like the quorum of the day (line 5).
- Its total, 0.00033277 USD per question, is known and is the lowest of the table. Line 5 has the same errors and abstentions (0) but a cost of calls that is N/A, and its known part alone is already 0.0118483 / 20 = 0.00059 USD per question, more than line 6.

**Check:** before delivery, the value is compared with an exact SQL query written without a model for the type of question (period, age at a date, age at the order, product list, combinations). The exact query is code, not a model call: it adds no call, no token and no API-equivalent cost, so line 6 keeps 20 calls. When the two values differ, the figure is not delivered and a person answers. The same check applies to the next model of the rule when the first model is unavailable.

This differs from the written rule of TD 2 ([`td2/C-routing/step3-policy.md`](../td2/C-routing/step3-policy.md)), which plans a 3-of-5 quorum for F1 and F3 customer figures: for the customer figure, we keep the exact query on every family, because it adds no call and it detects a shared wrong value that a quorum accepts (DEMO-SQL-C11, [`td2/B-consensus`](../td2/B-consensus/README.md)).

**If no exact query exists for a type of question**, the fallback is the 2-of-3 quorum of the day (line 5), whose errors and abstentions part is 0 on our 20 questions.

## Limits of this decision

- Our routing rule was chosen from the same 20 questions, so its 20 of 20 is in-sample and optimistic (found by Pair A, [`review-A.md`](review-A.md); also limit 5 of [`analysis.md`](analysis.md)).
- The frequencies are observations on this batch of 20 questions: 0 wrong of 20 does not mean an error rate of 0 (the interval and the reading at its upper bound are in [`analysis.md`](analysis.md), Pair C).
- The exact query exists on this test bench because our 20 questions have reference queries; in production, it exists only for the types of question that the team has written in advance.

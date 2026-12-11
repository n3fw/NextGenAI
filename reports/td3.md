# TD 3 report - Quantifying and deciding (11 December 2026)

DIA3, Subgroup 4. Pack `2026-12-10-students-6`. All the files of the session are in [`td3/`](../td3/README.md); data of the day copied as received.

## Step 2 - The outcomes and the decision (Pair B: Lydia CHAIB, Quentin PERRIGAULT)

### Work done

| Task | Evidence |
|---|---|
| Copied the data of the day into `td3/`, as received | [`day-prices.csv`](../td3/day-prices.csv), [`traces-day-model.csv`](../td3/traces-day-model.csv), [`traces-day-model.jsonl`](../td3/traces-day-model.jsonl), [`modified-case-en.md`](../td3/modified-case-en.md) |
| Right / wrong / no-answer counts of the six configurations, first table and modified case, with our `vote_k_sur_n` for the two quorums | [`outcomes.py`](../td3/outcomes.py), [`outcomes.csv`](../td3/outcomes.csv); command `python td3/outcomes.py` |
| Decision for a named use case | [`decision.md`](../td3/decision.md) |
| The three slides | [`slides_td3.pptx`](../td3/slides_td3.pptx) |
| Review of Pair C: tipping point and interval recomputed | [`review-B.md`](../td3/review-B.md) |
| Modified case of the day: new decision and difference explained line by line | [`modified-case.md`](../td3/modified-case.md) |
| Three links of `slide3-sources.md` followed for Pair C | [`slide3-sources.md`](../td3/slide3-sources.md), last section |

### Results

**Counts** (out of 20 questions; same values in Pair A's table [`configuration-comparison-en.csv`](../td3/configuration-comparison-en.csv)):

| Line | Configuration | Right | Wrong | No answer |
|---|---|---|---|---|
| 1 | gpt-oss-20b alone | 18 | 2 (C02, C11) | 0 |
| 2 | gpt-oss-120b alone | 19 | 1 (C17) | 0 |
| 3 | day model alone (ling-3.0-flash-sante:free, replay) | 18 | 2 (C18, C19) | 0 |
| 4 | 2-of-3 quorum of TD 2 (120b, north-mini-code, qwen) | 16 | 0 | 4 (C10, C16, C17, C19) |
| 5 | 2-of-3 quorum of the day (120b, 20b, day model) | 20 | 0 | 0 |
| 6 | our routing rule of TD 2 (first model of each question) | 20 | 0 | 0 |

All the wrong answers are on the questions that filter customers on their age. The errors of gpt-oss-120b, gpt-oss-20b and the day model never fall on the same question, which is why their quorum gets 20 of 20.

**Decision.** Use case: figure shown to a customer; an error costs 200 USD and an abstention 2 USD (example values of Lecture 3). Recommended configuration: **line 6, our routing rule, checked by an exact SQL query before delivery** (fallback model included). Total cost per question: 0.00033277 USD, against 10.00039060 USD for gpt-oss-120b alone and an N/A total for the quorum of the day (known part already 0.00059 USD).

**Modified case** (gpt-oss-120b withdrawn): line 6 keeps 20 right, 0 wrong, 0 no answer; the rule calls its next model, so its cost goes from 0.00033277 to 0.00035574 USD per question. The recommendation does not change; the withdrawal costs 0.00002297 USD per question.

### What worked, what changed

- The counts were computed twice, by our script and by Pair A's `build_table.py`: the six lines match. Pair A recomputed our decision ([`review-A.md`](../td3/review-A.md)) and found no error in the figures.
- **The recommendation changed during the session.** Our first draft recommended the quorum of the day (line 5). We then chose an exact query as the check of the routing rule for a customer figure: it adds no model call, so line 6 became admissible, with the same errors and abstentions (0) and a lower, known cost. The decision was rewritten before the commit of 15:30.
- **The first version of the slides had two inaccurate points**, found when we checked them: the column of slide 3 named "API-equivalent" held the total cost (errors included), and slide 1 described the day model's error on C19 wrongly. The slides were rebuilt with three cost columns (API-equivalent, real spend, total) and the causes read in the SQL of the traces.
- Pair A found a missing limit (in-sample result of the routing rule): added to `decision.md` and to slide 3.

### Facts and hypotheses

- Observed: the counts, the costs and the totals above, on our 20 questions.
- Hypothesis: the routing rule keeps a low error rate on new questions. It is not shown by our batch: the rule was chosen on these same 20 questions.

### Limits

- 20 questions, not independent, not drawn from real traffic; 0 wrong of 20 still allows a real error rate up to 16.1 % (95 % interval, [`analysis.md`](../td3/analysis.md)).
- The routing rule and its next models were chosen on the same 20 questions: their 20 of 20 is in-sample and optimistic.
- The costs of an error and of an abstention are the example values of the lecture, not figures given by a business.
- An exact query exists only for the types of question written in advance; otherwise we fall back to the quorum of the day.
- The day-model lines are replays.

### Contributions

- **Lydia CHAIB:** data of the day in `td3/`; counts (`outcomes.py`, `outcomes.csv`); `decision.md`; `modified-case.md`; rebuilt slides; three links of `slide3-sources.md`; review of Pair C with Quentin.
- **Quentin PERRIGAULT:** first version of the three slides (commit `ded98d9`), their content for slides 1 and 2; review of Pair C with Lydia.

### Next steps

- Follow the error rate of the routing rule on new questions, not on the 20 that built it.
- In production: every week, a random sample of real questions checked by an exact query or a person, with the error rate and its 95 % interval, per model version.

## Step 1 - The configuration table (Pair A)

To be written by Pair A.

## Step 3 - The analysis (Pair C)

To be written by Pair C.

# TD 3 report - Quantifying and deciding (11 December 2026)

DIA3, Subgroup 4. Pack `2026-12-10-students-6`. All the files of the session are in [`td3/`](../td3/README.md); data of the day copied as received.

## Step 1 - The configuration table (Pair A: Elea SCHOM, Clorie HU)

| Task | Member | Evidence |
|---|---|---|
| Ran `build_table.py` on the data of the day and pushed the configuration table | Elea SCHOM | `td3/build_table.py`, `td3/configuration-comparison-en.csv` |
| Wrote the call computed by hand (C11, 0.00057421 USD) | Elea SCHOM | `td3/README.md`, section "One call computed by hand"; trace line `groq:openai/gpt-oss-120b:C11` in `td1/traces-td1.csv` |
| Applied the two fixes after review: known subtotal N/A instead of 0, CSV line endings | Elea SCHOM | `td3/build_table.py`; `td3/review-C.md` (finding of Pair C) |
| Built the table of the modified case (gpt-oss-120b withdrawn) | Elea SCHOM | `td3/modified-case-table.csv`, `python td3/build_table.py --modified` |
| Checked the prices of the day: date, source, no borrowed price | Clorie HU | `td3/day-prices.csv`; price table in `td3/README.md` |
| Compared our counts (correct, incorrect, abstentions) with Pair B | Clorie HU | `td3/outcomes.csv` vs `td3/configuration-comparison-en.csv`: identical on the six lines |
| Wrote the review of Pair B (decision and slides recomputed) | Clorie HU | `td3/review-A.md` |

**Results:**
- Routing rule p2: 0.00033277 USD per question, 20 of 20.
- gpt-oss-120b alone: 0.00039060 USD per question.
- gpt-oss-20b alone: 0.00020182 USD per question.
- Day model and both quorums: N/A, because these models have no paid route.
- Modified case: the routing rule costs 0.00035574 USD per question and still gets 20 of 20.

**Checked by another pair:** Pair C recomputed lines 1 and 6 and the call by hand (`td3/review-C.md`).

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

## Step 3 - The analysis (Pair C: Fabien RAMEL, Rayan IGUERCHA)

### Work done

| Task | Evidence |
|---|---|
| Tipping point, 95 % interval, decision re-read at the upper bound, limits | [`analysis.md`](../td3/analysis.md) |
| Script that reads Pair A's table and prints every figure of the analysis, first table and modified case | [`analysis.py`](../td3/analysis.py); commands `python td3/analysis.py` and `python td3/analysis.py --modified` |
| Review of Pair A: one cost line recomputed from the raw traces | [`review-C.md`](../td3/review-C.md) |
| The "Tipping point" and "Uncertainty" cards of slide 3 | [`slides_td3.pptx`](../td3/slides_td3.pptx), slide 3 |
| Sources of the figures of slide 3, one line per figure | [`slide3-sources.md`](../td3/slide3-sources.md) |

### Results

**Tipping point.** Line 6 (our routing rule) against line 1 (gpt-oss-20b alone), moving variable E = cost of one error: 0.00020182 + 2/20 × E = 0.00033277, so **E = 0.0013 USD per error**. Below, gpt-oss-20b alone is cheaper; above, the routing rule is cheaper. A customer figure costs 200 USD per error: far above.

- Against line 2 (gpt-oss-120b alone) there is no tipping point: line 6 has cheaper calls (0.00033277 against 0.00039060) and fewer wrong answers (0 against 1).
- Lines 3, 4 and 5 have an N/A cost. The known part of line 5 alone, 0.0118483 / 20 = 0.000592 USD per question, is already above line 6.

**Uncertainty.** Line 6 has 0 wrong of 20: 95 % Wilson interval from 0 % to 16.1 %.

| Reading (customer figure, USD per question) | Line 6 | Line 1 | Cheaper |
|---|---|---|---|
| Observed rates (0 of 20 and 2 of 20) | 0.00033277 | 20.00020182 | line 6 |
| Line 6 at its upper bound (16.1 %), line 1 as observed | 32.23 | 20.00 | line 1 |
| Both at their upper bound (16.1 % and 30.1 %) | 32.23 | 60.21 | line 6 |

The two intervals overlap: the 20 questions do not prove that line 6 errs less than gpt-oss-20b alone. With the exact-query check, a wrong value that is caught costs an abstention (2 USD): 0.32 USD per question at the upper bound.

**Modified case** (gpt-oss-120b withdrawn): line 6 costs 0.00035574 USD per question, the tipping point against line 1 moves to 0.0015 USD per error, the interval does not change (0 wrong of 20). The recommendation does not change.

### What worked, what changed

- Our figures were recomputed by Pair B ([`review-B.md`](../td3/review-B.md)): tipping point, intervals and upper-bound cost confirmed, no error in the figures.
- We recomputed line 6 of Pair A from the raw rows of `td1/traces-td1.csv` (15 calls of gpt-oss-120b, 5 of gpt-oss-20b): same tokens and same cost, 0.00033277 USD per question.
- **Our first reading at the upper bound was one-sided** (found by Pair B). It compared line 6 at its upper bound with line 1 at its observed rate and concluded that the decision did not hold, which read as a contradiction of `decision.md`. We added the reading with both lines at their upper bound and the effect of the exact-query check.
- **Our first `review-C.md` was pushed with an unfinished note between brackets** (found by Pair B). It now says what was found and what was fixed.
- We found that `build_table.py` wrote CRLF line endings, so a rebuild showed the table as modified on Linux. Fixed by Pair A (commit `61bc3e8`).
- The script first printed only one reading at the upper bound; it now prints the three readings, so that every figure of `analysis.md` and of slide 3 comes from one command.

### Facts and hypotheses

- Observed: on our 20 questions, line 6 has 0 wrong answers and the lowest known cost; the tipping point against line 1 is 0.0013 USD per error.
- Hypothesis: line 6 keeps fewer errors than gpt-oss-20b alone on new questions. The intervals overlap and the rule was built on these same questions, so our batch does not show it.

### Limits

- 20 questions, not independent (five families, one database), not drawn from real traffic: no general error rate, no lasting ranking, no guaranteed bound.
- Line 6 is scored on the questions that built it: its 20 of 20 is optimistic.
- The reference values exist only on this bench; the day-model lines are replays.
- The costs of an error and of an abstention are the example values of the lecture.
- The cost of the check (writing the exact queries, the person who answers on a mismatch) is not quantified.
- A tipping point could be computed only between lines with a known cost (1, 2 and 6).

### Contributions

- **Fabien RAMEL and Rayan IGUERCHA** worked together on every file of the step: the analysis (`analysis.md`, `analysis.py`), the review of Pair A (`review-C.md`), the two cards of slide 3 and `slide3-sources.md`, and the fixes that followed the review of Pair B.
- **Fabien RAMEL** also pushed the files of the pair to the repository.

### Next steps

- Measure the routing rule on at least 35 new questions: with zero wrong answers, the upper bound of the interval goes below 10 %.
- Quantify the cost of the check (exact queries and human answers) and add it to the total cost per question.

**AI contributions:** Claude helped us.

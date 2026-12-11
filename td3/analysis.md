# TD 3 - Step 3: tipping point, uncertainty, limits (Pair C)

Pair C: Fabien RAMEL, Rayan IGUERCHA

- **Inputs:** pair A's table [`configuration-comparison-en.csv`](configuration-comparison-en.csv) (cost per question at the prices of the day, right / wrong / no-answer counts out of 20, which match pair B's [`outcomes.csv`](outcomes.csv)).
- **Our use case:** a figure shown to a customer, as decided by pair B ([`decision.md`](decision.md)): 200 USD per error, 2 USD per abstention (Lecture 3, slide 31, example values). The internal dashboard (2 USD per error, 2 USD per abstention) is computed too, for comparison.
- **Reproduce the figures:** `python td3/analysis.py` (no network, no key). It reads pair A's table; no figure is typed by hand except the two costs above.

## 1. Tipping point

Total cost per question = call cost per question + (wrong ÷ 20) × error cost + (no answer ÷ 20) × abstention cost

### Which two configurations

Only lines 1, 2 and 6 have a known cost. Line 6 (our routing rule p2) is the cheapest total for both use cases. The other lines cannot be cheaper at any realistic error cost:

| Line | Against line 6 | Why line 6 is cheaper |
|---|---|---|
| 2. gpt-oss-120b alone | 0.00039060 vs 0.00033277 USD per question; 1 wrong vs 0 | cheaper calls and fewer errors: cheaper at every error cost, no tipping point |
| 5. quorum of the day | known part alone 0.0118483 ÷ 20 = 0.000592 USD per question; 0 wrong, 0 no answer on both | its known part is already above line 6, whatever the day model would cost |
| 4. quorum of TD 2 | known part alone 0.0275504 ÷ 20 = 0.001378 USD per question; 4 no answers | higher known part and 4 more abstentions |
| 3. day model alone | cost N/A; 2 wrong | its errors alone cost 2/20 × E, above 0.00033277 as soon as E > 0.0033 USD |

The only real trade-off is line 6 against **line 1 (gpt-oss-20b alone)**: line 1 has cheaper calls, line 6 has 2 fewer wrong answers.

### Equation (moving variable: the cost of one error, E)

Line 6: 0.00033277 + 0/20 × E + 0/20 × 2
Line 1: 0.00020182 + 2/20 × E + 0/20 × 2

E* = (0.00033277 − 0.00020182) ÷ (2/20) = 0.00013095 ÷ 0.1 = **0.0013 USD per error**

- **Below 0.0013 USD per error:** gpt-oss-20b alone is cheaper.
- **Above 0.0013 USD per error:** our routing rule is cheaper.
- **Our use case is in the "above" region:** a customer figure costs 200 USD per error, about 150,000 times the tipping point. The dashboard (2 USD) is above too. Paying 0.00013 USD more per question to avoid 2 wrong answers out of 20 is worth it as soon as an error costs more than about a tenth of a cent.

### The same comparison with the other moving variables

- **Wrong-answer rate of line 6:** the totals become equal when line 6 reaches 10.0 % wrong (2 of 20), for both use cases. Measured: 0 of 20.
- **Call cost of line 6:** equal at 0.2002 USD per question (dashboard) or 20.0002 USD (customer figure), about 600 and 60,000 times the measured 0.00033277.

## 2. Uncertainty (95 % interval)

Rate used in the decision: wrong answers of line 6, **0 of 20**.

Wilson interval, z = 1.96, n = 20 (Lecture 3, slide 35): **from 0 % to 16.1 %**. Zero wrong answers on 20 questions does not mean "no error": the rule of three alone allows about 3/20 = 15 %.

| Line | Wrong | 95 % interval |
|---|---|---|
| 1. gpt-oss-20b alone | 2 of 20 | 2.8 % to 30.1 % |
| 2. gpt-oss-120b alone | 1 of 20 | 0.9 % to 23.6 % |
| 3. day model alone | 2 of 20 | 2.8 % to 30.1 % |
| 4. quorum of TD 2 | 0 of 20 | 0 % to 16.1 % |
| 5. quorum of the day | 0 of 20 | 0 % to 16.1 % |
| 6. our routing rule | 0 of 20 | 0 % to 16.1 % |

### Decision re-read at the upper bound

Total cost per question for a customer figure (200 USD per error), in USD. Three readings, from the script (section 5 of its output, which also gives the dashboard):

| Reading | Line 6 (routing) | Line 1 (gpt-oss-20b alone) | Cheaper |
|---|---|---|---|
| a) Observed rates: 0 of 20 and 2 of 20 | 0.00033277 | 20.00020182 | line 6 |
| b) Line 6 at its upper bound (16.1 %), line 1 at its observed rate (10 %) | 32.2264 | 20.0002 | line 1 |
| c) Both at their upper bound (16.1 % and 30.1 %) | 32.2264 | 60.2078 | line 6 |

- **Strictest reading (b):** the order is reversed. If line 6 errs as often as its interval allows while line 1 stays at what we observed, line 1 is cheaper. On this reading, the decision does not hold on the model counts alone.
- **Same caution on both lines (c):** line 6 stays cheaper, 32.23 USD against 60.21 USD.
- **What the two readings say together:** the two intervals overlap (0 to 16.1 % and 2.8 to 30.1 %). The 20 questions show that line 6 did better on this bench; they do not prove that it errs less than gpt-oss-20b alone in general. To get an upper bound below 10 % with zero wrong answers, 35 questions are needed (Wilson; the rule of three gives 30).

This does not contradict the recommendation of [`decision.md`](decision.md):

- Line 1 is a single model with no check, which is not admissible for a customer figure. It is used here to compute the tipping point, not as an alternative recommendation.
- The recommendation is line 6 **with a deterministic check**: an exact query compares the value before delivery, and a person answers when they differ. A wrong value caught this way costs an abstention (2 USD), not an error (200 USD). At its upper bound, line 6 with its check costs 0.00033277 + 0.161 × 2 = 0.32 USD per question, on the types of question that have an exact query.

In production, the rate has to be followed on a weekly random sample of real traffic, checked exactly, with its 95 % interval.

## 3. Limits

1. The 20 questions are not independent (five families on one database) and are not drawn from real traffic.
2. The reference values exist only on this bench; in production there is no reference answer.
3. The day-model lines are replays of a run of 2026-09-25: original counters, not a consumption of the day.
4. 20 questions give no general error rate, no lasting ranking of the models and no guaranteed error bound, for a single model or a quorum.
5. **Line 6 is scored on the questions that built it.** Rule p2 chose, for each family, the model that was right on these same 20 TD 1 questions. Its 20 / 20 is therefore optimistic by construction; it has to be measured on new questions.
6. The costs of an error and of an abstention are the example values of the lecture, not figures set by a business.
7. The cost of the check is not in the table: the exact query calls no model, but writing and maintaining these queries, and the person who answers when the values differ, have a cost we did not quantify. An exact query exists only for the types of question written in advance.
8. API-equivalent cost is not an invoice (no context cache, no volume discount). The real spend was 0 USD (free plans). The prices are those of 2026-12-02 and will change.

## 4. Review

Pair B recomputes the tipping point of section 1: see its review file.

Change made after the review: the reading at the upper bound compared line 6 at its upper bound with line 1 at its observed rate only. We added reading c), with both lines at their upper bound, and the two reasons why this section does not contradict `decision.md`. No figure of the first version changed.

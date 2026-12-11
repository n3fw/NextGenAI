# Review B - the tipping point of Pair C, recomputed by Pair B

Reviewers: Lydia CHAIB, Quentin PERRIGAULT (Pair B). Reviewed: Step 3 (Pair C), [`analysis.md`](analysis.md) and [`analysis.py`](analysis.py), version of commit `c034da6` (14:40).

## What we recomputed

| Claim of Pair C | How we checked | Result |
|---|---|---|
| Tipping point, line 6 (routing rule) against line 1 (gpt-oss-20b alone), moving variable E = cost of one error: E = 0.0013 USD | by hand, from Pair A's table: 0.00020182 + 2/20 × E = 0.00033277 + 0/20 × E, so E = 0.00013095 / 0.1 = 0.0013095 USD | confirmed: 0.0013 USD per error |
| Line 6 against line 2 (gpt-oss-120b alone): no tipping point | line 6 has cheaper calls (0.00033277 < 0.00039060) and fewer wrong answers (0 < 1) | confirmed: line 6 is cheaper for every E ≥ 0 |
| Choice of line 1 as the only real trade-off | lines 3, 4 and 5 have an N/A cost; the known part of line 5 alone, 0.0118483 / 20 = 0.000592 USD, is already above line 6 | confirmed |
| 95 % Wilson intervals: 0 of 20 → 0 % to 16.1 %; 1 of 20 → 0.9 % to 23.6 %; 2 of 20 → 2.8 % to 30.1 % | Wilson formula of Lecture 3, slide 35, z = 1.96, n = 20 | confirmed |
| Line 6 at its upper bound: 32.23 USD per question for a customer figure | 0.00033277 + 0.16113 × 200 = 32.2264 USD | confirmed |
| Counts used (0 wrong for line 6, 2 wrong for line 1) | compared with our [`outcomes.csv`](outcomes.csv) (`python td3/outcomes.py`) | identical |
| `python td3/analysis.py` prints the figures of `analysis.md` | ran it from the root of the repository | identical |

## What we found

1. **The reading at the upper bound was one-sided.** It compared line 6 at its upper bound (32.23 USD) with line 1 at its observed rate (20.00 USD), and concluded that the decision does not hold. Read with the same caution on both lines (line 1 at 30.1 %), line 1 costs 60.21 USD and line 6 stays cheaper. The section also read as a contradiction of [`decision.md`](decision.md).
2. **An unfinished note in `review-C.md`:** "[fixed by Pair A / to fix: ...]" was left between brackets, so the review did not say what was fixed.

No error in the figures.

## What was fixed

- Finding 1: fixed by Pair C (commit `0a184a2`, 14:51). `analysis.md` now gives three readings: observed rates, line 6 alone at its upper bound, both lines at their upper bound (32.23 against 60.21 USD). It explains why this does not contradict `decision.md`: line 1 has no check and is not admissible for a customer figure, and with the exact-query check a caught wrong value costs an abstention (at most 0.32 USD per question at the upper bound).
- Finding 2: fixed by Pair C in the same commit: `review-C.md` now says what was found and what was fixed.

We checked the fixed version: the new figures (60.2078 USD for line 1 at 30.1 %) are right, and no figure of the first version changed.

**Status:** the tipping point and the interval are correct.

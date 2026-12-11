# Review A - one decision of Pair B, recomputed by Pair A

Reviewers: Elea SCHOM, Clorie HU (Pair A). Reviewed: Step 2 (Pair B), [`decision.md`](decision.md) and [`slides_td3.pptx`](slides_td3.pptx).

## What we recomputed

| Claim of Pair B | How we recomputed it | Result |
|---|---|---|
| Line 2 (gpt-oss-120b alone), customer figure: 10.00039060 USD per question | 0.00039060 + 1/20 x 200 + 0/20 x 2, with 0.00039060 from line 2 of `configuration-comparison-en.csv` and the wrong answer C17 read in `td1/traces-td1.csv` | confirmed: 10.00039060 |
| Line 1 (gpt-oss-20b alone): 20.00020182 USD per question | 0.00020182 + 2/20 x 200 (wrong answers C02, C11) | confirmed: 20.00020182 |
| Line 6 (routing rule p2) is the lowest known total: 0.00033277 USD per question | 0.00033277 + 0/20 x 200 + 0/20 x 2 | confirmed: 0.00033277 |
| Line 5 cannot be cheaper than line 6 | known subtotal 0.0118483 / 20 = 0.00059242 > 0.00033277, before the day model's calls are counted | confirmed |
| Counts of `outcomes.csv` equal those of our table | compared the six lines (correct, incorrect, abstentions) of the two files | confirmed: identical on the six lines |
| The check of line 6 adds no call | the exact query is code, not a model call: line 6 keeps 20 attempts in our table | confirmed |
| Figures of the three slides | compared every figure of `slides_td3.pptx` (rates 19/18/18/15/14/13, prices, totals of lines 1 to 6, E = 0.0013, interval 0 % to 16.1 %) with our table and `decision.md`; checked the causes of slide 1 in the traces (e.g. day model on C18: its SQL keeps only orders placed on the birthday) | confirmed: identical |

## Found

1. No error in the figures of `decision.md` or of the slides.
2. A missing limit: our routing rule p2 was chosen in TD 2 from the same 20 questions on which it is now evaluated (for each family, the model that was right on these cells). Its 20 of 20 is an in-sample result and is optimistic. Neither slide 3 nor `decision.md` says it.

## Fixed

- Pair A added the sentence of Pair B to the `limitations` column of line 6 of the table (the check of a customer figure is an exact query, for the next model too), so that the table and the decision say the same thing.
- Line endings of the CSV fixed in `build_table.py` (`lineterminator="\n"`), as asked by Pair C in `review-C.md`.
- Finding 2: sent to Pair B, to add to the limits of slide 3 and of `decision.md`.

**Status:** the decision and the slides recomputed are correct.

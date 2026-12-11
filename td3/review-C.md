# Review C - one cost line of Pair A, recomputed by Pair C

Reviewers: Fabien RAMEL, Rayan IGUERCHA (Pair C). Reviewed: Step 1 (Pair A), [`configuration-comparison-en.csv`](configuration-comparison-en.csv).

## What we checked

| Claim of Pair A | How we checked | Result |
|---|---|---|
| Line 6 (our routing rule p2): 20 calls, 12814 input and 5224 output tokens, 0.0066554 USD, 0.00033277 USD per question | our own script on the raw rows of `td1/traces-td1.csv`: gpt-oss-120b on C01 to C14 and C20, gpt-oss-20b on C15 to C19, prices of `td3/day-prices.csv` | confirmed: 20 calls, 12814 / 5224 tokens, 0.0066554 USD, 0.00033277 per question |
| Line 1 (gpt-oss-20b alone): 0.0040363 USD | by hand: (12814 × 0.17 + 5161 × 0.36) / 1,000,000 = (2178.38 + 1857.96) / 1,000,000 | confirmed: 0.00403634 USD, ÷ 20 = 0.00020182 |
| Hand-computed call in the README (gpt-oss-120b, C11) | read the row: 632 input, 515 output (420 reasoning inside); (632 × 0.33 + 515 × 0.71) / 1,000,000 | confirmed: 0.00057421 USD |
| Right + wrong + no answer = 20 on every line | read the six lines | confirmed |
| `python td3/build_table.py` rebuilds the table from a fresh clone | ran it on a fresh copy of the repository, on Linux | same content, figure for figure; only the line endings differ (the script writes CRLF, the committed file has LF), so on Linux `git status` shows the file as modified after a rebuild |

## What we found

- No error in the figures: the costs we recomputed are equal to Pair A's.
- One minor point that is not a figure: the line endings of the table after a rebuild (last row above).

## What was fixed

- Nothing had to be fixed in the table.
- The line endings were fixed by Pair A (commit `61bc3e8`): `lineterminator="\n"` in the `csv.DictWriter` of `build_table.py`. We rebuilt both tables again on Linux (`python td3/build_table.py`, then `--modified`): `git status` stays clean.

**Status:** the cost line recomputed is correct.

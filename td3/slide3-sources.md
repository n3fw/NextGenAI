# TD 3 - Step 6: sources of the figures of slide 3 (Pair C)

Written by Pair C: Fabien RAMEL, Rayan IGUERCHA. Slide: [`slides_td3.pptx`](slides_td3.pptx), slide 3 "The recommended configuration" (version of commit `b473ac0`, 15:08, with the "Tipping point" and "Uncertainty" cards completed by Pair C).

One line per figure of the slide. Every command runs from the root of the repository, with no network and no key (`python3` on macOS / Linux).

- Table of Pair A: [`configuration-comparison-en.csv`](configuration-comparison-en.csv), rebuilt by `python td3/build_table.py`. A row is named by its `configuration` column.
- Counts of Pair B: [`outcomes.csv`](outcomes.csv), rows `first`, rebuilt by `python td3/outcomes.py`.
- Prices: [`day-prices.csv`](day-prices.csv). File line 2 = gpt-oss-120b, 0.33 / 0.71 USD per million tokens (input / output). File line 3 = gpt-oss-20b, 0.17 / 0.36. Both dated 2026-12-02, Groq Developer.
- Traces: [`../td1/traces-td1.csv`](../td1/traces-td1.csv) (real, 2026-10-21) and [`traces-day-model.csv`](traces-day-model.csv) (replay of 2026-09-25). A trace line is named by its `cell_id`.

## Use case

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| Cost of an error, 200 USD | [`decision.md`](decision.md), section "Use case" | example value of Lecture 3, slide 31 (figure shown to a customer); not measured |
| Cost of an abstention, 2 USD | [`decision.md`](decision.md), section "Use case" | example value of Lecture 3, slide 31; not measured |
| Date of the prices, 2026-12-02 | `day-prices.csv`, column `price_date`, file lines 2 and 3 | data of the day, copied as received |

## Wrong / no answer (out of 20 questions)

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| Line 1, gpt-oss-20b alone: 2 wrong, 0 no answer | `outcomes.csv`, row `first,1`; table of Pair A, row `1. gpt-oss-20b alone`, columns `incorrect`, `abstentions` | `td1/traces-td1.csv`, `groq:openai/gpt-oss-20b:C02` (0 against 590320) and `groq:openai/gpt-oss-20b:C11` (322160 against 446690) |
| Line 2, gpt-oss-120b alone: 1 wrong, 0 no answer | `outcomes.csv`, row `first,2`; table of Pair A, row `2. gpt-oss-120b alone` | `td1/traces-td1.csv`, `groq:openai/gpt-oss-120b:C17` (80190 against 258180) |
| Line 3, day model alone: 2 wrong, 0 no answer | `outcomes.csv`, row `first,3`; table of Pair A, row `3. day model alone` | `td3/traces-day-model.csv`, `openrouter:inclusionai/ling-3.0-flash-sante:free:C18` (25290 against 62480) and `...:C19` (0 against 1990); replayed lines |
| Line 4, quorum of TD 2: 0 wrong, 4 no answer | `outcomes.csv`, row `first,4` (C10, C16, C17, C19); table of Pair A, row `4. quorum 2-of-3 of TD 2` | `td1/traces-td1.csv`, last attempt of gpt-oss-120b, north-mini-code and qwen3.8-27b on the 20 questions; vote by `vote_k_sur_n` (n = 3, k = 2) |
| Line 5, quorum of the day: 0 wrong, 0 no answer | `outcomes.csv`, row `first,5`; table of Pair A, row `5. quorum 2-of-3 of the day` | `td1/traces-td1.csv` (gpt-oss-120b, gpt-oss-20b) and `td3/traces-day-model.csv` (day model), 20 questions; vote by `vote_k_sur_n` (n = 3, k = 2) |
| Line 6, routing rule: 0 wrong, 0 no answer | `outcomes.csv`, row `first,6`; table of Pair A, row `6. our routing rule (p2)` | `td1/traces-td1.csv`: gpt-oss-120b on C01 to C14 and C20, gpt-oss-20b on C15 to C19 (rule p2, [`../td2/C-routing/step3-policy.md`](../td2/C-routing/step3-policy.md)) |

## API-equivalent cost per question (USD excluding tax)

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| **Line 6, routing rule: 0.00033277 USD per question** (traced to the tokens) | table of Pair A, row `6. our routing rule (p2)`, column `api_equivalent_per_question_usd_ex_tax`; `python td3/build_table.py` | `td1/traces-td1.csv`: 15 lines of gpt-oss-120b (C01 to C14, C20) = 9538 input and 3058 output tokens; 5 lines of gpt-oss-20b (C15 to C19) = 3276 input and 2166 output tokens. Prices: `day-prices.csv` file lines 2 and 3, 2026-12-02. (9538 × 0.33 + 3058 × 0.71 + 3276 × 0.17 + 2166 × 0.36) / 1,000,000 = 0.0066554 USD; ÷ 20 = 0.00033277. Recomputed by us in [`review-C.md`](review-C.md) |
| Line 1, gpt-oss-20b alone: 0.00020182 USD per question | table of Pair A, row `1. gpt-oss-20b alone`, same column | `td1/traces-td1.csv`: the 20 lines `groq:openai/gpt-oss-20b:C01` to `C20` = 12814 input and 5161 output tokens. Price: `day-prices.csv` file line 3, 2026-12-02. (12814 × 0.17 + 5161 × 0.36) / 1,000,000 = 0.0040363 USD; ÷ 20 |
| Line 2, gpt-oss-120b alone: 0.00039060 USD per question | table of Pair A, row `2. gpt-oss-120b alone`, same column | `td1/traces-td1.csv`: the 20 lines `groq:openai/gpt-oss-120b:C01` to `C20` = 12814 input and 5047 output tokens. Price: `day-prices.csv` file line 2, 2026-12-02. (12814 × 0.33 + 5047 × 0.71) / 1,000,000 = 0.0078120 USD; ÷ 20 |
| Line 3, day model alone: N/A | table of Pair A, row `3. day model alone`, coverage 0/20 | `day-prices.csv` file line 7: no paid route for `inclusionai/ling-3.0-flash-sante:free` (2026-12-02), so no price is applied |
| Line 4, quorum of TD 2: N/A | table of Pair A, row `4. quorum 2-of-3 of TD 2`, coverage 39/59, known subtotal 0.0275504 USD | `day-prices.csv` file line 5: no paid route for `cohere/north-mini-code:free`; the known subtotal covers gpt-oss-120b and qwen3.8-27b only |
| Line 5, quorum of the day: N/A | table of Pair A, row `5. quorum 2-of-3 of the day`, coverage 40/60, known subtotal 0.0118483 USD | `day-prices.csv` file line 7: no paid route for the day model; the known subtotal covers the two gpt-oss models only |

## Real spend per question

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| Lines 1 to 6: 0 USD | table of Pair A, columns `actual_spend_usd_ex_tax` (0.00 on the six rows) and `actual_spend_evidence` | Groq Free plan with no payment method (account read 2026-10-21, [`../reports/td1.md`](../reports/td1.md)); OpenRouter `cost_native` = 0 in the traces. Never added to the API-equivalent cost |

## Total cost per question (USD)

Total = calls per question + wrong / 20 × 200 + no answer / 20 × 2.

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| Line 1: 20.00020182 USD per question | [`decision.md`](decision.md), table, line 1; `python td3/analysis.py`, section 5, reading a) | 0.00020182 (above) + 2/20 × 200 + 0/20 × 2 |
| Line 2: 10.00039060 USD per question | [`decision.md`](decision.md), table, line 2; `python td3/analysis.py`, section 1 (10.000391) | 0.00039060 (above) + 1/20 × 200 + 0/20 × 2 |
| Line 3: N/A, errors 20.00 USD | [`decision.md`](decision.md), table, line 3; `python td3/analysis.py`, section 1 | calls N/A; 2/20 × 200 = 20.00 |
| Line 4: N/A, abstentions 0.40 USD | [`decision.md`](decision.md), table, line 4; `python td3/analysis.py`, section 1 | calls N/A; 0/20 × 200 + 4/20 × 2 = 0.40 |
| Line 5: N/A, 0.00 USD | [`decision.md`](decision.md), table, line 5; `python td3/analysis.py`, section 1 | calls N/A; 0 wrong and 0 no answer |
| Line 6: 0.00033277 USD per question | [`decision.md`](decision.md), table, line 6; `python td3/analysis.py`, section 5, reading a) | 0.00033277 (above) + 0/20 × 200 + 0/20 × 2 |

## Tipping point, uncertainty, limits

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| Equation 0.00020182 + 2/20 × E = 0.00033277 | [`analysis.md`](analysis.md), section 1 "Equation" | call cost and wrong count of line 1 and of line 6 (above) |
| Tipping point, E ≈ 0.0013 USD per error | `python td3/analysis.py`, section 2 (0.001309); [`analysis.md`](analysis.md), section 1; recomputed by Pair B in [`review-B.md`](review-B.md) | (0.00033277 − 0.00020182) ÷ (2/20) = 0.0013095 |
| Wrong answers of line 6: 0 of 20 | `outcomes.csv`, row `first,6` | see "Wrong / no answer", line 6 |
| 95 % interval of line 6: 0 % to 16.1 % | `python td3/analysis.py`, section 4; [`analysis.md`](analysis.md), section 2 | Wilson formula, z = 1.96, 0 wrong, n = 20 (Lecture 3, slide 35) |
| Upper bound of line 6: 16.1 % wrong | `python td3/analysis.py`, section 4, row `6. our routing rule (p2)` | Wilson formula, z = 1.96, 0 wrong, n = 20 |
| Line 6 at its upper bound: 32.23 USD per question | `python td3/analysis.py`, section 5, customer-facing figure, reading b) (32.2264); [`analysis.md`](analysis.md), section 2, reading b) | 0.00033277 + 0.16113 × 200; checked by Pair B in [`review-B.md`](review-B.md) |
| Line 1 as observed: 20.00 USD per question | same output, reading b) (20.0002) | total of line 1 above, 2 wrong of 20 |
| Upper bound of line 1: 30.1 % wrong | `python td3/analysis.py`, section 4, row `1. gpt-oss-20b alone` | Wilson formula, z = 1.96, 2 wrong, n = 20 |
| Line 1 at its own upper bound: 60.21 USD per question | `python td3/analysis.py`, section 5, customer-facing figure, reading c) (60.2078); [`analysis.md`](analysis.md), section 2, reading c) | 0.00020182 + 0.30104 × 200 |
| Line 6 at its upper bound with the exact check: 0.32 USD per question | `python td3/analysis.py`, section 5, reading d) (0.3226); [`analysis.md`](analysis.md), section 2 | 0.00033277 + 0.16113 × 2: a wrong value that is caught costs an abstention (2 USD) |
| Customer figure: 200 USD per error, above the tipping point | [`decision.md`](decision.md), section "Use case"; [`analysis.md`](analysis.md), section 1 | 200 against 0.0013 USD per error |
| 20 questions; 20 of 20 for the routing rule | `outcomes.csv`, row `first,6` (20 correct); [`../td1/reference-td1.csv`](../td1/reference-td1.csv) (C01 to C20) | [`analysis.md`](analysis.md), section 3, limits 1 and 5 |

## Three links followed by another pair

Followed by Pair B (Lydia CHAIB, Quentin PERRIGAULT), from a copy of the repository at commit `f04f463`.

| Figure followed | Value found at the source | Result |
|---|---|---|
| Line 6, 0.00033277 USD per question (traced to the tokens) | `td1/traces-td1.csv`, last attempt of the 15 gpt-oss-120b lines (C01 to C14, C20): 9538 input and 3058 output tokens; of the 5 gpt-oss-20b lines (C15 to C19): 3276 input and 2166 output tokens. `day-prices.csv` file line 2: gpt-oss-120b 0.33 / 0.71, file line 3: gpt-oss-20b 0.17 / 0.36, both 2026-12-02. Total 0.0066554 USD, ÷ 20 = 0.00033277 | found: same tokens, same prices, same value |
| Line 4, quorum of TD 2: 0 wrong, 4 no answer | `outcomes.csv`, row `first,4`: correct 16, incorrect 0, abstentions 4, no-answer cases C10 C16 C17 C19 | found: same value |
| 95 % interval of line 6: 0 % to 16.1 % | `python td3/analysis.py`, section 4: "6. our routing rule (p2): 0 of 20 -> 0.0% to 16.1%" | found: same value |

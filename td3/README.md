# TD 3

To be completed during the TD 3 session. The report will be [`reports/td3.md`](../reports/td3.md).

Data of the day of 11/12/2026, copied as received: [`day-prices.csv`](day-prices.csv), [`traces-day-model.csv`](traces-day-model.csv), [`traces-day-model.jsonl`](traces-day-model.jsonl), [`modified-case-en.md`](modified-case-en.md).

## Step 1 (Pair A): the configuration table

Rebuild from the root of the repository (no network, no key; `python3` on macOS / Linux):

```bash
python td3/build_table.py              # td3/configuration-comparison-en.csv (prices of the day)
python td3/build_table.py --modified   # td3/modified-case-table.csv (gpt-oss-120b withdrawn, Step 5)
```

[`build_table.py`](build_table.py) reads:
- `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/reference-td1.csv` and `td3/day-prices.csv`;
- our `vote_k_sur_n` from `td1/skeleton-multi-llm-en.py`, used for the two quorum lines.

The rules it applies are written at the top of the file.

### Prices of the day used

| Model | Paid route | Input / output, USD per million tokens | Date | Source |
|---|---|---|---|---|
| openai/gpt-oss-120b | Groq Developer | 0.33 / 0.71 (**updated**, was 0.15 / 0.60) | 2026-12-02 | https://console.groq.com/docs/models |
| openai/gpt-oss-20b | Groq Developer | 0.17 / 0.36 (**updated**, was 0.075 / 0.30) | 2026-12-02 | https://console.groq.com/docs/models |
| qwen/qwen3.8-27b | Groq Developer | 0.80 / 4.00 (unchanged) | 2026-12-02 | https://console.groq.com/docs/models |
| cohere/north-mini-code:free | none documented | N/A | 2026-10-14 | kit, methode-cout-en.md, step 2 |
| dots-studio/dots-3-note-preview:free | none documented | N/A | 2026-10-14 | kit, methode-cout-en.md, step 2 |
| inclusionai/ling-3.0-flash-sante:free (day model) | none: no endpoint serves this model | N/A | 2026-12-02 | https://openrouter.ai/api/v1/models/inclusionai/ling-3.0-flash-sante/endpoints |

### One call computed by hand

- **Trace line:** `td1/traces-td1.csv`, `cell_id` = `groq:openai/gpt-oss-120b:C11`: question **C11**, model `groq:openai/gpt-oss-120b`, attempt 1, verdict correct, value 446690.
- **Tokens:** `tokens_prompt` = 632, `tokens_completion` = 515. The 420 `tokens_reasoning` are already inside the 515 and are not added again.
- **Prices of the day:** 0.33 USD per million input tokens, 0.71 USD per million output tokens (Groq Developer, read 2026-12-02, `td3/day-prices.csv` line 2).
- **Calculation:** (632 × 0.33 + 515 × 0.71) / 1,000,000 = (208.56 + 365.65) / 1,000,000 = **0.00057421 USD excluding tax**.
- **Real spend of this call:** 0 USD (Groq Free plan, no payment method; `cost_native` empty).

### Notes on the table

- The table follows the columns of the template `configuration-comparison-en.csv`, plus a `coverage` column (costed_attempts / known_usage_attempts), written on every line.
- `access_failures` counts the calls refused before any answer (HTTP 429, 401, 403, 404) and the network errors with no status and no token counter. In our traces: 4 HTTP 429 of qwen3.8-27b (C16 twice, C18, C19), no network error.

- **Line 4.** Its outcomes (16 right, 0 wrong, 4 abstentions) are the same as our TD 2 comparison (`td2/A-quorum/compare-quorums.py`), which checks the vote.
- **Line 6** is our rule p2: gpt-oss-120b on F1, F2, F2b and F3, and gpt-oss-20b on the combinations with age.
  - The script recomputes the first model of each family from the TD 1 rates.
  - It stops if this choice differs from the written rule.
- **N/A lines.** Lines 3, 4 and 5 are N/A because north-mini-code and the day model have no paid route of the exact same model. Their known subtotal and coverage are given.

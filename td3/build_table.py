#!/usr/bin/env python3
"""TD 3, Step 1 (Pair A) and Step 5: the configuration table, from the stored traces.

No network, no key, standard library only. From the root of the repository:

    python td3/build_table.py                 # table of the day  -> td3/configuration-comparison-en.csv
    python td3/build_table.py --modified      # modified case     -> td3/modified-case-table.csv

Inputs (read, never modified):
  td1/traces-td1.csv        100 cells of TD 1, all attempts, nature real
  td3/traces-day-model.csv  20 lines of the day model, nature replay
  td1/reference-td1.csv     the 20 checked reference values
  td3/day-prices.csv        dated prices of the paid routes (prices of the day)
  td1/skeleton-multi-llm-en.py  our vote_k_sur_n (TD 2), used for the quorum lines

Rules applied (Lecture 3, slides 23 to 29; TD 3 assignment, Step 1):
  - one call = (tokens_prompt x input price + tokens_completion x output price) / 1e6;
    reasoning tokens are already inside tokens_completion and are not added again;
  - every call is counted in attempts (retries, every quorum member);
  - a call refused before any answer (HTTP 429/401/403/404) costs 0, proof = its status;
  - a call with tokens but no dated price of the exact same model is not costed: N/A;
  - N/A is never written as 0; coverage = costed_attempts / known_usage_attempts;
  - real spend and API-equivalent cost are two columns, never added;
  - costs are divided by the 20 questions asked;
  - final verdict per model and question = last attempt (date_utc order);
  - the vote never reads the reference: comparison after the decision.
"""
import argparse
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
TD1, TD3 = ROOT / "td1", ROOT / "td3"
CASES = [f"C{i:02d}" for i in range(1, 21)]
REFUSED = {"401", "403", "404", "429"}

M120 = ("groq", "openai/gpt-oss-120b")
M20 = ("groq", "openai/gpt-oss-20b")
QWEN = ("groq", "qwen/qwen3.8-27b")
NORTH = ("openrouter", "cohere/north-mini-code:free")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")
TD1_MODELS = [M120, M20, QWEN, NORTH, DOTS]
SHORT = {M120: "gpt-oss-120b", M20: "gpt-oss-20b", QWEN: "qwen3.8-27b", NORTH: "north-mini-code",
         DOTS: "dots-3-note-preview", DAY: "ling-3.0-flash-sante (day model)"}

# Question families of our TD 2 routing rule (td2/C-routing/step3-policy.md, policy p2).
FAMILIES = {
    "F1 period": ["C01", "C04", "C05", "C06", "C07", "C20"],
    "F3 product list": ["C03", "C12", "C13", "C14"],
    "F2 age on a date": ["C02", "C08", "C09", "C11"],
    "F2b age at the order": ["C10"],
    "Combinations with age": ["C15", "C16", "C17", "C18", "C19"],
}
# Written rule p2, column "First model called", and column "If the first model is
# unavailable" for a model that is unavailable while its provider is up (first entry).
WRITTEN_FIRST = {"F1 period": M120, "F3 product list": M120, "F2 age on a date": M120,
                 "F2b age at the order": M120, "Combinations with age": M20}
WRITTEN_NEXT = {"F1 period": M20, "F3 product list": M20, "F2 age on a date": QWEN,
                "F2b age at the order": M20, "Combinations with age": M120}

COLUMNS = ["configuration", "panel", "threshold", "nature", "attempts", "access_failures",
           "known_usage_attempts", "costed_attempts", "coverage", "input_tokens", "output_tokens",
           "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax",
           "actual_spend_usd_ex_tax", "actual_spend_evidence", "correct", "incorrect", "abstentions",
           "price_date", "price_source", "trace_file", "limitations"]


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_vote():
    spec = importlib.util.spec_from_file_location("student_skeleton", TD1 / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def load_prices():
    prices = {}
    for row in read_csv(TD3 / "day-prices.csv"):
        key = (row["provider"], row["model_id"])
        try:
            pin, pout = float(row["input_usd_per_million"]), float(row["output_usd_per_million"])
        except ValueError:
            pin = pout = None  # N/A: no paid route of the exact same model
        prices[key] = {"in": pin, "out": pout, "date": row["price_date"], "source": row["price_source"],
                       "route": row["paid_route"]}
    return prices


def load_calls(withdrawn=None):
    """All calls per (provider, model), in date order. A withdrawn model becomes one
    refused call (HTTP 404, no value, no tokens) per question sent to it."""
    rows = read_csv(TD1 / "traces-td1.csv") + read_csv(TD3 / "traces-day-model.csv")
    calls = {}
    for r in rows:
        key = (r["provider"], r["model_requested"])
        r["trace_file"] = "td3/traces-day-model.csv" if r["nature"] == "replay" else "td1/traces-td1.csv"
        calls.setdefault(key, []).append(r)
    for key in calls:
        calls[key].sort(key=lambda r: (r["date_utc"], int(r["attempts"] or 1)))
    if withdrawn:
        calls[withdrawn] = [{"provider": withdrawn[0], "model_requested": withdrawn[1], "case_id": c,
                             "value": "", "verdict": "not_executed", "http_status": "404",
                             "error": "model withdrawn on 2026-12-11 (td3/modified-case-en.md)",
                             "tokens_prompt": "", "tokens_completion": "", "cost_native": "",
                             "attempts": "1", "nature": "modified case", "trace_file": "td3/modified-case-en.md"}
                            for c in CASES]
    return calls


def last_value(calls, model, case):
    """Value of the last attempt, or None (no value, invalid SQL, refused call)."""
    rows = [r for r in calls.get(model, []) if r["case_id"] == case]
    if not rows:
        return None
    last = rows[-1]
    if last["verdict"] in {"correct", "incorrect"} and last["value"] not in {"", None}:
        return int(last["value"])
    return None


def td1_rate(calls, model, cases, references):
    return sum(1 for c in cases if last_value(calls, model, c) == references[c])


def routing_plan(calls, references, withdrawn=None):
    """Our rule p2: on each family, the free TD 1 model with the best rate, ties broken
    by the total out of 20 (rates read from the TD 1 traces, never from the day model).
    The computed choice is checked against the written rule. If the chosen model is
    withdrawn, the rule's next model for an unavailable model is called after the
    refused call."""
    td1_calls = load_calls()  # rates always measured on the original TD 1 traces
    totals = {m: td1_rate(td1_calls, m, CASES, references) for m in TD1_MODELS}
    plan = {}
    for family, cases in FAMILIES.items():
        best = max(TD1_MODELS, key=lambda m: (td1_rate(td1_calls, m, cases, references), totals[m]))
        if best != WRITTEN_FIRST[family]:
            raise SystemExit(f"Code and written rule disagree on {family}: {best} vs {WRITTEN_FIRST[family]}")
        for c in cases:
            plan[c] = [best] if best != withdrawn else [best, WRITTEN_NEXT[family]]
    return plan


def rows_for(calls, model, cases=None):
    return [r for r in calls.get(model, []) if cases is None or r["case_id"] in cases]


def cost_block(call_rows, prices):
    attempts = len(call_rows)
    refused = [r for r in call_rows if r["http_status"] in REFUSED]
    known = [r for r in call_rows if r["tokens_prompt"] not in {"", None}]
    # a network error: no HTTP status, no token counter -> access failure, cost N/A
    network_na = [r for r in call_rows if r not in refused and r not in known]
    costed, subtotal = 0, 0.0
    tin = tout = 0
    for r in known:
        tin += int(r["tokens_prompt"])
        tout += int(r["tokens_completion"])
        p = prices.get((r["provider"], r["model_requested"]))
        if p and p["in"] is not None:
            costed += 1
            subtotal += (int(r["tokens_prompt"]) * p["in"] + int(r["tokens_completion"]) * p["out"]) / 1_000_000
    complete = costed == len(known) and not network_na
    return {"attempts": attempts, "access_failures": len(refused) + len(network_na), "known_usage_attempts": len(known),
            "costed_attempts": costed, "coverage": f"{costed}/{len(known)}",
            "input_tokens": tin, "output_tokens": tout,
            "api_equivalent_usd_ex_tax": f"{subtotal:.7f}" if complete else "N/A",
            "known_subtotal_usd_ex_tax": f"{subtotal:.7f}" if (costed or not known) else "N/A",
            "api_equivalent_per_question_usd_ex_tax": f"{subtotal / 20:.8f}" if complete else "N/A"}


def spend_block(call_rows):
    """Real spend: cost_native when the provider gives it; for Groq rows (cost_native
    empty) 0 with the proof of the free plan; a refused call is not billed."""
    total, evidence = 0.0, set()
    for r in call_rows:
        if r["http_status"] in REFUSED:
            evidence.add(f"refused calls (HTTP {r['http_status']}): not billed")
        elif r["cost_native"] not in {"", None}:
            total += float(r["cost_native"])
            evidence.add("OpenRouter cost_native = 0 in the trace" + (" (replayed run of 2026-09-25)" if r["nature"] == "replay" else ""))
        elif r["provider"] == "groq":
            evidence.add("Groq Free plan, no payment method (reports/td1.md, td1/five-model-summary-en.csv; account read 2026-10-21)")
        else:
            return "N/A", "no cost_native and no proof of a free plan"
    return f"{total:.2f}", "; ".join(sorted(evidence))


def price_info(models, prices):
    dates, sources = [], []
    for m in models:
        p = prices[m]
        tag = SHORT[m].split(" ")[0]
        if p["in"] is None:
            dates.append(f"{tag}: N/A ({p['date']})")
            sources.append(f"{tag}: {p['route']} ({p['source']})")
        else:
            dates.append(f"{tag}: {p['in']}/{p['out']} USD per M tokens, {p['date']}")
            sources.append(f"{tag}: {p['route']}, {p['source']}")
    return "; ".join(dates), "; ".join(sources)


def outcomes(decided, references):
    right = sum(1 for c, v in decided.items() if v is not None and v == references[c])
    wrong = sum(1 for c, v in decided.items() if v is not None and v != references[c])
    none = sum(1 for v in decided.values() if v is None)
    assert right + wrong + none == 20
    return right, wrong, none


def build(withdrawn=None):
    references = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(TD1 / "reference-td1.csv")}
    prices = load_prices()
    calls = load_calls(withdrawn)
    vote = load_vote()
    table = []

    def line(name, panel, threshold, models, call_rows, decided, limits):
        r, w, a = outcomes(decided, references)
        natures = sorted({row["nature"] for row in call_rows})
        line_ = {"configuration": name, "panel": " + ".join(SHORT[m] for m in panel), "threshold": threshold,
                 "nature": " + ".join(natures)}
        line_.update(cost_block(call_rows, prices))
        line_["actual_spend_usd_ex_tax"], line_["actual_spend_evidence"] = spend_block(call_rows)
        line_.update({"correct": r, "incorrect": w, "abstentions": a})
        line_["price_date"], line_["price_source"] = price_info(models, prices)
        line_["trace_file"] = "; ".join(sorted({row["trace_file"] for row in call_rows}))
        line_["limitations"] = limits
        table.append(line_)

    base_limit = "20 questions of one test bench; no general error rate"
    for name, m, extra in [("1. gpt-oss-20b alone", M20, ""),
                           ("2. gpt-oss-120b alone", M120, ""),
                           ("3. day model alone", DAY, "; replayed lines (run of 2026-09-25), not a consumption of the day; no paid route documented: cost N/A")]:
        line(name, [m], "1 of 1", [m], rows_for(calls, m),
             {c: last_value(calls, m, c) for c in CASES}, base_limit + extra)

    for name, panel, extra in [
        ("4. quorum 2-of-3 of TD 2", [M120, NORTH, QWEN], "; north-mini-code has no paid route: total N/A, known subtotal = gpt-oss-120b + qwen"),
        ("5. quorum 2-of-3 of the day", [M120, M20, DAY], "; day model replayed and without paid route: total N/A, known subtotal = the two gpt-oss models"),
    ]:
        decided = {}
        for c in CASES:
            proposals = [SimpleNamespace(provider=p, model_requested=mod, value=last_value(calls, (p, mod), c),
                                         verdict="executed" if last_value(calls, (p, mod), c) is not None else "error")
                         for p, mod in panel]
            result = vote(proposals, 2)  # our vote_k_sur_n; the reference is not passed
            decided[c] = result["value"] if result["consensus"] else None
        call_rows = [r for m in panel for r in rows_for(calls, m)]
        line(name, panel, "2 of 3", panel, call_rows, decided, base_limit + extra)

    plan = routing_plan(calls, references, withdrawn)
    call_rows, decided, used = [], {}, []
    for c in CASES:
        value = None
        for m in plan[c]:
            call_rows += rows_for(calls, m, {c})
            if m not in used:
                used.append(m)
            value = last_value(calls, m, c)
            if value is not None:
                break
        decided[c] = value
    routing_limit = ("rule p2 (td2/C-routing/step3-policy.md): first model called per family; "
                     "for a customer figure, the check is an exact reference query (SQL, no model call, no token cost), for the next model too; " + base_limit)
    if withdrawn:
        routing_limit += "; gpt-oss-120b withdrawn: refused call then the rule's next model (20b on F1, F3, F2b; qwen on F2)"
    line("6. our routing rule (p2)", used, "1 model per question", used, call_rows, decided, routing_limit)
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--modified", action="store_true", help="modified case of the day: gpt-oss-120b withdrawn")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    table = build(M120 if args.modified else None)
    out = TD3 / ("modified-case-table.csv" if args.modified else "configuration-comparison-en.csv")
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    show = ["configuration", "attempts", "access_failures", "known_usage_attempts", "costed_attempts",
            "input_tokens", "output_tokens", "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax",
            "api_equivalent_per_question_usd_ex_tax", "actual_spend_usd_ex_tax", "correct", "incorrect", "abstentions"]
    print("| " + " | ".join(show) + " |")
    print("|" + "---|" * len(show))
    for row in table:
        print("| " + " | ".join(str(row[k]) for k in show) + " |")
    print(f"\nWritten: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

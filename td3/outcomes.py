#!/usr/bin/env python3
"""TD 3, Step 2 (Pair B): right, wrong and no-answer counts of the six configurations.

Reads the TD 1 traces and the traces of the day model, takes the last attempt of
each model on each question, and runs our vote_k_sur_n for the two quorums.
The reference is compared after the decision. Writes td3/outcomes.csv.

    python td3/outcomes.py          # from the root of the repository

Two cases: "first" (the data of the day) and "modified" (openai/gpt-oss-120b withdrawn:
every call is refused, no value; a quorum keeps n = 3 and k = 2; the routing rule
calls the next model of its text for a model in 429).
"""
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
csv.field_size_limit(10_000_000)

spec = importlib.util.spec_from_file_location("skeleton", ROOT / "td1" / "skeleton-multi-llm-en.py")
skeleton = importlib.util.module_from_spec(spec)
sys.modules["skeleton"] = skeleton
spec.loader.exec_module(skeleton)


def vote(proposals, k):
    return skeleton.Orchestrateur.vote_k_sur_n(None, proposals, k)


DAY_MODEL = "inclusionai/ling-3.0-flash-sante:free"
WITHDRAWN = "openai/gpt-oss-120b"
CASES = [f"C{i:02d}" for i in range(1, 21)]
COMBINED = {"C15", "C16", "C17", "C18", "C19"}
F2 = {"C02", "C08", "C09", "C11"}

# Read the traces: last attempt of each model on each question
rows = []
for path in (ROOT / "td1" / "traces-td1.csv", ROOT / "td3" / "traces-day-model.csv"):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows += list(csv.DictReader(f))

last = {}
provider = {}
reference = {}
for r in rows:
    key = (r["model_requested"], r["case_id"])
    if key not in last or int(r["attempts"]) >= int(last[key]["attempts"]):
        last[key] = r
    provider[r["model_requested"]] = r["provider"]
    reference[r["case_id"]] = int(r["reference"])


def value(model, case, withdrawn):
    """The value of the last attempt, or None (no value, or model withdrawn)."""
    if model in withdrawn:
        return None
    r = last[(model, case)]
    if r["verdict"] in ("correct", "incorrect") and r["value"] != "":
        return int(r["value"])
    return None


def count(values):
    """values: one decided value (or None) per question -> right, wrong, no answer."""
    right = sum(1 for c, v in zip(CASES, values) if v is not None and v == reference[c])
    wrong = sum(1 for c, v in zip(CASES, values) if v is not None and v != reference[c])
    return right, wrong, values.count(None)


def alone(model, withdrawn):
    return [value(model, c, withdrawn) for c in CASES]


def quorum(panel, withdrawn):
    decided = []
    for c in CASES:
        proposals = []
        for m in panel:
            v = value(m, c, withdrawn)
            proposals.append(SimpleNamespace(provider=provider[m], model_requested=m, value=v,
                                             verdict="executed" if v is not None else "error"))
        result = vote(proposals, 2)
        decided.append(result["value"] if result["consensus"] else None)
    return decided


def routing(withdrawn):
    """Our TD 2 rule (td2/C-routing/step3-policy.md, p2): gpt-oss-20b on combinations,
    gpt-oss-120b elsewhere; first model in 429: qwen on F2, gpt-oss-20b elsewhere."""
    decided = []
    for c in CASES:
        model = "openai/gpt-oss-20b" if c in COMBINED else "openai/gpt-oss-120b"
        if model in withdrawn:
            model = "qwen/qwen3.8-27b" if c in F2 else "openai/gpt-oss-20b"
        decided.append(value(model, c, withdrawn))
    return decided


LINES = [
    ("1", "openai/gpt-oss-20b alone", lambda w: alone("openai/gpt-oss-20b", w)),
    ("2", "openai/gpt-oss-120b alone", lambda w: alone("openai/gpt-oss-120b", w)),
    ("3", "day model alone (" + DAY_MODEL + ")", lambda w: alone(DAY_MODEL, w)),
    ("4", "2-of-3 quorum of TD 2 (120b, north-mini-code, qwen)",
     lambda w: quorum(["openai/gpt-oss-120b", "cohere/north-mini-code:free", "qwen/qwen3.8-27b"], w)),
    ("5", "2-of-3 quorum of the day (120b, 20b, day model)",
     lambda w: quorum(["openai/gpt-oss-120b", "openai/gpt-oss-20b", DAY_MODEL], w)),
    ("6", "routing rule of TD 2 (first model of each question)", routing),
]

out = []
for case_name, withdrawn in (("first", ()), ("modified", (WITHDRAWN,))):
    for line, name, decide in LINES:
        values = decide(withdrawn)
        right, wrong, none = count(values)
        wrong_cases = [c for c, v in zip(CASES, values) if v is not None and v != reference[c]]
        none_cases = [c for c, v in zip(CASES, values) if v is None]
        out.append({"case": case_name, "line": line, "configuration": name,
                    "correct": right, "incorrect": wrong, "abstentions": none,
                    "incorrect_cases": " ".join(wrong_cases), "no_answer_cases": " ".join(none_cases)})
        print(f"{case_name:8} line {line}  {right:2} right  {wrong} wrong  {none:2} no answer  {name}")

with open(ROOT / "td3" / "outcomes.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(out)
print("written: td3/outcomes.csv")

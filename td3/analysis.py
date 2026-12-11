"""TD 3, Step 3 (Pair C): tipping points, 95 % interval, decision re-read at the upper bound.

Run from the root of the repository (no network, no key; python3 on macOS / Linux):
    python td3/analysis.py              # first table (td3/configuration-comparison-en.csv)
    python td3/analysis.py --modified   # modified case (td3/modified-case-table.csv)

Every figure is read from pair A's table. The only values typed here are the costs of an
error and of an abstention (Lecture 3, slide 31, example values).
"""
import csv
import sys
from math import sqrt

N = 20  # questions asked
USE_CASES = {  # USD per wrong answer, USD per abstention (Lecture 3, slide 31, example values)
    "internal dashboard": (2.0, 2.0),
    "customer-facing figure": (200.0, 2.0),
}
RECOMMENDED = "6"  # our routing rule p2 (line 6)
CHALLENGER = "1"   # gpt-oss-20b alone (line 1): the cheapest line with a known cost

MODIFIED = "--modified" in sys.argv
TABLE = "td3/modified-case-table.csv" if MODIFIED else "td3/configuration-comparison-en.csv"


def load(path):
    lines = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cost = r["api_equivalent_per_question_usd_ex_tax"]
            lines[r["configuration"].split(".")[0]] = {
                "name": r["configuration"],
                "cost": None if cost == "N/A" else float(cost),
                "wrong": int(r["incorrect"]),
                "abst": int(r["abstentions"]),
                "right": int(r["correct"]),
            }
    return lines


def risk_part(c, e, a, wrong=None):
    """(wrong / N) x error cost + (abstentions / N) x abstention cost."""
    w = c["wrong"] if wrong is None else wrong
    return w / N * e + c["abst"] / N * a


def total(c, e, a, wrong=None):
    """Total cost per question; None when the call cost is N/A."""
    return None if c["cost"] is None else c["cost"] + risk_part(c, e, a, wrong)


def tipping_error_cost(x, y, a):
    """Error cost at which the totals of x and y are equal (None if same wrong count)."""
    dw = (x["wrong"] - y["wrong"]) / N
    if dw == 0:
        return None
    return ((y["cost"] - x["cost"]) + (y["abst"] - x["abst"]) / N * a) / dw


def wilson(k, n=N, z=1.96):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


L = load(TABLE)
rec, cha = L[RECOMMENDED], L[CHALLENGER]
print(f"Table: {TABLE}\n")

print("=== 1. Total cost per question (USD excl. tax) ===")
for use, (e, a) in USE_CASES.items():
    print(f"-- {use}: error {e}, abstention {a}")
    for k, c in L.items():
        t = total(c, e, a)
        t_txt = f"{t:.6f}" if t is not None else f"N/A (calls N/A, errors + abstentions = {risk_part(c, e, a):.4f})"
        print(f"   {c['name']}: {t_txt}   [right {c['right']}, wrong {c['wrong']}, no answer {c['abst']} of {N}]")

print("\n=== 2. Tipping points on the error cost (lines with a known cost) ===")
known = [c for c in L.values() if c["cost"] is not None]
a0 = list(USE_CASES.values())[0][1]  # abstention cost, the same in both use cases
for i, x in enumerate(known):
    for y in known[i + 1:]:
        safer, other = (x, y) if x["wrong"] < y["wrong"] else (y, x)
        e_star = tipping_error_cost(safer, other, a0)
        if e_star is None:
            print(f"{x['name']} vs {y['name']}: same wrong count, the error cost cannot separate them")
        elif e_star <= 0:
            print(f"{safer['name']} vs {other['name']}: no tipping point ({e_star:.6f}): "
                  f"{safer['name']} is cheaper for every error cost >= 0")
        else:
            print(f"{safer['name']} vs {other['name']}: equal at {e_star:.6f} USD per error "
                  f"(below: {other['name']}; above: {safer['name']})")

print(f"\n=== 3. Other moving variables: {rec['name']} vs {cha['name']} ===")
for use, (e, a) in USE_CASES.items():
    r_star = (total(cha, e, a) - rec["cost"] - rec["abst"] / N * a) / e
    c_star = total(cha, e, a) - risk_part(rec, e, a)
    print(f"-- {use}: equal when the wrong rate of {rec['name']} reaches {r_star:.2%} "
          f"({r_star * N:.2f} of {N}); or when its call cost reaches {c_star:.4f} USD per question "
          f"(measured {rec['cost']:.8f})")

print("\n=== 4. 95 % Wilson interval on the wrong-answer rate (z = 1.96, n = 20) ===")
for c in L.values():
    lo, hi = wilson(c["wrong"])
    print(f"{c['name']}: {c['wrong']} of {N} -> {lo:.1%} to {hi:.1%}")

print(f"\n=== 5. Decision re-read at the upper bound: {rec['name']} vs {cha['name']} ===")
hi = wilson(rec["wrong"])[1]
for use, (e, a) in USE_CASES.items():
    worst = total(rec, e, a, wrong=hi * N)
    alt = total(cha, e, a)
    print(f"-- {use}: {rec['name']} at {hi:.1%} wrong ({hi * N:.2f} of {N}) = {worst:.4f} "
          f"vs {cha['name']} at its observed rate = {alt:.4f} -> "
          f"{'decision holds' if worst <= alt else 'decision does NOT hold'}")

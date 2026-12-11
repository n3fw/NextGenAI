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
            known = r["known_subtotal_usd_ex_tax"]
            lines[r["configuration"].split(".")[0]] = {
                "name": r["configuration"],
                "cost": None if cost == "N/A" else float(cost),
                "known": None if known == "N/A" else float(known),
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
        if t is not None:
            t_txt = f"{t:.6f}"
        else:
            part = "N/A" if c["known"] is None else f"{c['known'] / N:.6f}"
            t_txt = (f"N/A (calls N/A, known part of the calls {part} per question, "
                     f"errors + abstentions = {risk_part(c, e, a):.4f})")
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
hi_rec, hi_cha = wilson(rec["wrong"])[1], wilson(cha["wrong"])[1]


def cheaper(rec_total, cha_total):
    return rec["name"] if rec_total <= cha_total else cha["name"]


for use, (e, a) in USE_CASES.items():
    rec_obs, cha_obs = total(rec, e, a), total(cha, e, a)
    rec_hi = total(rec, e, a, wrong=hi_rec * N)
    cha_hi = total(cha, e, a, wrong=hi_cha * N)
    # with the exact-query check, a wrong value is caught before delivery and costs an abstention
    rec_hi_checked = rec["cost"] + (hi_rec + rec["abst"] / N) * a
    print(f"-- {use}")
    print(f"   a) observed rates ({rec['wrong']} and {cha['wrong']} of {N}): "
          f"{rec_obs:.8f} vs {cha_obs:.8f} -> cheaper: {cheaper(rec_obs, cha_obs)}")
    print(f"   b) line {RECOMMENDED} at its upper bound ({hi_rec:.1%}, {hi_rec * N:.2f} of {N}), "
          f"line {CHALLENGER} at its observed rate: "
          f"{rec_hi:.4f} vs {cha_obs:.4f} -> cheaper: {cheaper(rec_hi, cha_obs)}")
    print(f"   c) both at their upper bound ({hi_rec:.1%} and {hi_cha:.1%}): "
          f"{rec_hi:.4f} vs {cha_hi:.4f} -> cheaper: {cheaper(rec_hi, cha_hi)}")
    print(f"   d) line {RECOMMENDED} at its upper bound with the exact-query check "
          f"(a caught wrong value costs an abstention): {rec_hi_checked:.4f}")

print("\n=== 6. Questions needed, with zero wrong answers, for an upper bound below 10 % ===")
n_wilson = next(n for n in range(1, 10000) if wilson(0, n)[1] < 0.10)
print(f"Wilson: {n_wilson} questions (upper bound {wilson(0, n_wilson)[1]:.1%}); "
      f"rule of three: 3 / 0.10 = {3 / 0.10:.0f} questions")

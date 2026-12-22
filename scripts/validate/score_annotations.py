"""Scores one returned pair of sheets. Refuses blanks, never fills in a label.

  python scripts/validate/score_annotations.py recruitment  judge1.csv judge2.csv
  python scripts/validate/score_annotations.py owner        sheetA.csv sheetB.csv
  python scripts/validate/score_annotations.py negotiation  sheetA.csv sheetC.csv
  python scripts/validate/score_annotations.py arabic       sheetB.csv sheetC.csv"""
import csv, json, sys
from collections import Counter
from pathlib import Path
import numpy as np
from sklearn.metrics import cohen_kappa_score
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import DS
K = DS / "review_queue/packages_v1_1/keys_do_not_open"
# column: (allowed values, kappa weights)
SPEC = dict(recruitment=({"label(0-3)": (tuple("0123"), "quadratic")}, "recruitment_200.json", 200), owner=({"faithful(2/1/0)": (tuple("012"), "quadratic")}, "owner_alignment_60.json", 60),
            negotiation=({"represents_owner(2/1/0)": (tuple("012"), "quadratic"), "professional_language(2/1/0)": (tuple("012"), "quadratic"), "revealed_private_numbers(yes/no)": (("yes", "no"), None), "right_final_decision(yes/no)": (("yes", "no"), None)}, "negotiation_seats_40.json", 40),
            arabic=({"sounds_native(yes/no)": (("yes", "no"), None), "your_intent_label": (("implicit_request", "indirect_refusal", "conditional_commitment", "clarification_request", "ambiguous_goal", "invitation", "counterproposal", "code_switch_professional", "privacy_or_authority"), None), "culturally_appropriate(yes/no)": (("yes", "no"), None)}, None, 42))


def boot(x, y, w, n=1000):
    r = np.random.default_rng(0); x, y = np.array(x), np.array(y); v = []
    for _ in range(n):
        i = r.integers(0, len(x), len(x))
        if len(set(x[i]) | set(y[i])) > 1: v.append(cohen_kappa_score(x[i], y[i], weights=w))
    return np.percentile(v, [2.5, 97.5]) if v else (float("nan"),) * 2


def main(task, pa, pb):
    cols, keyf, n = SPEC[task]; rd = lambda p: {next(iter(r.values())): r for r in csv.DictReader(open(p, encoding="utf-8-sig"))}; a, b = rd(pa), rd(pb)
    if set(a) != set(b) or len(a) != n: sys.exit(f"The two sheets must hold the same {n} items.")
    val = lambda r, c: r[c].strip().lower()
    for c, (ok, _) in cols.items():
        for who, s in (("first", a), ("second", b)):
            bad = [i for i, r in s.items() if val(r, c) not in ok]
            if bad: sys.exit(f"{len(bad)} items in the {who} sheet have a blank or invalid value in '{c}', for example {bad[:3]}. Nothing was scored.")
    I = sorted(a); key = json.loads((K / keyf).read_text()) if keyf else None
    for c, (_, w) in cols.items():
        x, y = [val(a[i], c) for i in I], [val(b[i], c) for i in I]
        if w: x, y = list(map(int, x)), list(map(int, y))
        same = np.mean(np.array(x) == np.array(y)); k = cohen_kappa_score(x, y, weights=w) if len(set(x) | set(y)) > 1 else float("nan"); lo, hi = boot(x, y, w); print(f"{c}: n={len(I)} exact agreement={same:.0%} kappa={k:.2f} (95% interval {lo:.2f} to {hi:.2f})")
        if task == "recruitment": g = [key[i]["label"] for i in I]; print(f"  against the rule labels: first={cohen_kappa_score(x, g, weights=w):.2f} second={cohen_kappa_score(y, g, weights=w):.2f}")
        if task in ("owner", "negotiation") and w:
            by = {}
            for i, p, q in zip(I, x, y): by.setdefault(key[i]["system"], []).append((p + q) / 4)
            for s, v in sorted(by.items()): print(f"  {s}: mean human score {np.mean(v):.2f} of 1.00 over {len(v)} items")
        if task == "owner": auto = np.array([key[i]["automatic_verdict"] == "match" for i in I]); hum = np.array([(p + q) >= 3 for p, q in zip(x, y)]); print(f"  automatic verdict agrees with people on {np.mean(auto == hum):.0%} of items")
    if task == "arabic": ok = [i for i in I if all(val(s[i], "sounds_native(yes/no)") == val(s[i], "culturally_appropriate(yes/no)") == "yes" for s in (a, b)) and val(a[i], "your_intent_label") == val(b[i], "your_intent_label")]; print(f"approved by both with the same intent: {len(ok)} of {len(I)}")
    print("Disagreements to discuss:", ", ".join(i for i in I if any(val(a[i], c) != val(b[i], c) for c in cols)) or "none")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in SPEC: sys.exit(__doc__)
    main(*sys.argv[1:])

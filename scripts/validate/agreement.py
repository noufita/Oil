"""Cohen's kappa for the 100-item check: annotator vs annotator, and each annotator vs the rule labels.

  python scripts/validate/agreement.py sheet_annotator_A.csv sheet_annotator_B.csv"""
import csv, json, sys
from pathlib import Path
from sklearn.metrics import cohen_kappa_score
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import DS

rd = lambda p: {r["item"]: r for r in csv.DictReader(open(p, encoding="utf-8-sig"))}
a, b = map(rd, sys.argv[1:3]); key = json.loads((DS / "review_queue/agreement_100/key_do_not_open_before_annotation.json").read_text())
blank = [i for i in key if not a[i]["label"].strip() or not b[i]["label"].strip()]
if blank: sys.exit(f"{len(blank)} items still lack a label from one or both annotators.")
for t, w in (("candidate_relevance", "linear"), ("mandate_decision", None)):
    I = [i for i in key if a[i]["task"] == t]; x, y, k = [a[i]["label"].strip() for i in I], [b[i]["label"].strip() for i in I], [key[i]["label"] for i in I]
    if w: x, y, k = ([int(v) for v in z] for z in (x, y, k))
    print(f"{t}: n={len(I)} A-B kappa={cohen_kappa_score(x, y, weights=w):.2f}  A-rules={cohen_kappa_score(x, k, weights=w):.2f}  B-rules={cohen_kappa_score(y, k, weights=w):.2f}")

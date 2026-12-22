"""Does cost-sensitive learning rescue the rare negotiation acts, and does participant overlap inflate CaSiNo scores?

A small linear probe (TF-IDF + a few numbers), trained on train rows and read once on dev. It is a measuring tool, not a project component."""
import json, sys, warnings
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, recall_score, precision_score
from llm import EXP
warnings.filterwarnings("ignore", category=FutureWarning)
D = DS / "exports/negotiation_action_prediction"
get = lambda n, s: read_jsonl(D / f"{n}_v1_1.{s}.jsonl.gz")
text = lambda r, k=4: " ".join(("me " if e["speaker"] == r.get("role") else "you ") + (e.get("text") or e["act"]) for e in r["history"][-k:])


def feats(tr, *te, k=4, num=None):
    V = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True, max_features=30000).fit([text(r, k) for r in tr])
    f = lambda R: hstack([V.transform([text(r, k) for r in R]), csr_matrix(np.array([num(r) for r in R], float))]).tocsr(); return [f(x) for x in (tr, *te)]


NUM = lambda r: [r["own_score"] or 0, r["own_score"] is None, (r["own_score"] or 0) - (r["best_earlier_score"] or 0), min(r["n_offers_so_far"], 8) / 8, min(r["n_turns"], 40) / 40, r["meta"]["source"] == "casino"]


def report(y, p):
    L = ["accept", "keep_talking", "counter_offer", "reject", "walk_away"]; return dict(accuracy=round(float(np.mean(np.array(y) == np.array(p))), 3), macro_f1=round(f1_score(y, p, labels=L, average="macro", zero_division=0), 3),
        recall={l: round(v, 3) for l, v in zip(L, recall_score(y, p, labels=L, average=None, zero_division=0))}, precision={l: round(v, 3) for l, v in zip(L, precision_score(y, p, labels=L, average=None, zero_division=0))})


def main():
    tr, dv = get("offer_response", "train"), get("offer_response", "dev"); y, yd = [r["label"] for r in tr], [r["label"] for r in dv]; X, Xd = feats(tr, dv, num=NUM); out = dict(dev_counts=dict(Counter(yd)), train_counts=dict(Counter(y)))
    W = json.loads((DS / "exports/class_weights_v1_1.json").read_text())["weights"]["offer_response_v1_1"]
    fit = lambda X, y, w: LogisticRegression(C=1.0, max_iter=2000, class_weight=w).fit(X, y)
    out["majority"] = report(yd, [Counter(y).most_common(1)[0][0]] * len(yd)); cas = [i for i, r in enumerate(dv) if r["meta"]["source"] == "casino"]
    for n, w in (("linear_unweighted", None), ("linear_class_weighted", W)):
        p = fit(X, y, w).predict(Xd); out[n] = report(yd, p); out[n]["reject_on_casino_only"] = dict(rows=len(cas), rejections=sum(yd[i] == "reject" for i in cas), found=sum(yd[i] == p[i] == "reject" for i in cas), false_alarms=sum(p[i] == "reject" != yd[i] for i in cas))
    # participant overlap, CaSiNo only: same number of training rows, with and without people who are in dev
    ct = [i for i, r in enumerate(tr) if r["meta"]["source"] == "casino"]; clean = [i for i in ct if not tr[i]["person_overlap"]]; dirty = [i for i in ct if tr[i]["person_overlap"]]; cd = [i for i, r in enumerate(dv) if r["meta"]["source"] == "casino" and r["person_overlap"]]; g = lambda v: ["accept" if q == "accept" else "not" for q in v]; ov = {"clean": [], "overlapping": []}
    for s in range(20):
        r = np.random.default_rng(s)
        for n, I in (("clean", clean), ("overlapping", dirty)):
            J = r.choice(I, len(clean), replace=len(I) < len(clean)); ov[n].append(f1_score(g([yd[i] for i in cd]), fit(X[J], g([y[i] for i in J]), "balanced").predict(Xd[cd]), average="macro"))
    out["casino_person_overlap"] = dict(train_rows_each=len(clean), dev_rows=len(cd), macro_f1_clean=[round(float(np.mean(ov["clean"])), 3), round(float(np.std(ov["clean"])), 3)], macro_f1_overlapping=[round(float(np.mean(ov["overlapping"])), 3), round(float(np.std(ov["overlapping"])), 3)], note="accept vs not, 20 resamples (mean, sd)")
    bt, bd = get("breakdown", "train"), get("breakdown", "dev"); n2 = lambda r: [min(len(r["history"]), 60) / 60, sum(e["act"] == "offer" for e in r["history"]) / 5, r["meta"]["source"] == "casino"]; B, Bd = feats(bt, bd, k=8, num=n2); yb, ybd = np.array([r["label"] == "breakdown" for r in bt]), np.array([r["label"] == "breakdown" for r in bd]); p = fit(B, yb, "balanced").predict_proba(Bd)[:, 1]
    out["breakdown"] = dict(train_breakdowns=int(yb.sum()), dev_breakdowns=int(ybd.sum()), dev_dialogues=len(ybd), average_precision=round(float(average_precision_score(ybd, p)), 3), chance=round(float(ybd.mean()), 3), found_in_top_20=int(ybd[np.argsort(-p)[:20]].sum()))
    write_json(EXP / "negotiation_probe.json", out); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()

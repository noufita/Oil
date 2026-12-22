#!/usr/bin/env python3
"""Builds leakage-resistant split MANIFESTS (record ids only; no text) and verifies them.
Usage: python3 -I propose_splits.py RAW_DIR OUT_DIR      Seed fixed at 20261222."""
import csv, glob, itertools, json, os, random, re, sys
from collections import Counter, defaultdict
RAW, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); SEED = 20261222; rep = {}
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
def save(n, m): json.dump(m, open(os.path.join(OUT, n + ".json"), "w"), indent=0)

# 1. JobInterview: worker-disjoint. The worker graph is one giant component, so sessions that cross the cut are dropped.
d = json.load(open(os.path.join(RAW, "..", "raw_unz", "ji", "data.json")))
use = [x for x in d if x["status"] != "aborted" and len(x["comments"]) >= 4 and len({c["user_id"] for c in x["comments"]}) == 2]
W = lambda x: [u["worker_id"] for u in x["users"]]; cnt = Counter(w for x in use for w in W(x)); best = None
for t in range(400):   # random search over worker cuts; objective: keep sessions, subject to a >=150-session test set
    rng = random.Random(SEED + t); ws = sorted(cnt); rng.shuffle(ws); side = {}; load = Counter(); tot = sum(cnt.values())
    for w in ws:
        s = "test" if load["test"] < .22 * tot else "dev" if load["dev"] < .17 * tot else "train"; side[w] = s; load[s] += cnt[w]
    m = defaultdict(list)
    for x in use:
        a, b = (side[w] for w in W(x))
        if a == b: m[a].append(x["id"])
    if len(m["test"]) >= 150 and len(m["dev"]) >= 75 and (best is None or sum(map(len, m.values())) > best[0]): best = (sum(map(len, m.values())), dict(m), side)
if best:
    m = best[1]; by = {x["id"]: x for x in use}; ws = {k: {w for i in v for w in W(by[i])} for k, v in m.items()}
    save("jobinterview_worker_disjoint", m); rep["jobinterview"] = dict(usable=len(use), kept={k: len(v) for k, v in m.items()}, dropped_cross_cut=len(use) - best[0], worker_overlap={f"{a}-{b}": len(ws[a] & ws[b]) for a, b in itertools.combinations(ws, 2)}, status_by_split={k: dict(Counter(by[i]["status"] for i in v)) for k, v in m.items()})
else: rep["jobinterview"] = dict(usable=len(use), kept=None, note="no cut satisfied the minimum sizes")

# 2. CaSiNo: hold out whole priority pairs so that test bargaining problems are unseen.
c = json.load(open(os.path.join(RAW, "casino/data/casino.json"))); g = defaultdict(list)
for x in c: g[str(sorted(tuple(p["value2issue"][v] for v in ("High", "Medium", "Low")) for p in x["participant_info"].values()))].append(x["dialogue_id"])
k = sorted(g); random.Random(SEED).shuffle(k); m = {"test": sum((g[z] for z in k[:4]), []), "dev": sum((g[z] for z in k[4:7]), []), "train": sum((g[z] for z in k[7:]), [])}
save("casino_priority_pair_disjoint", m); rep["casino"] = dict(kept={a: len(b) for a, b in m.items()}, priority_pairs={"test": 4, "dev": 3, "train": len(k) - 7}, overlap=len(set(m["train"]) & set(m["test"])))

# 3. SkillSpan: keep the official split, delete duplicates, and remove from train/dev every sentence that also occurs in test.
S = {s: [json.loads(l) for l in open(os.path.join(RAW, f"skillspan/data/json/{s}.json"))] for s in ("test", "dev", "train")}; seen = set(); m = {}; before = {s: len(v) for s, v in S.items()}
bench = set()
for f in glob.glob(os.path.join(RAW, "skillbench/data/*test_annotations.csv")): bench |= {norm(x["sentence"]) for x in csv.DictReader(open(f, encoding="utf-8"))}
sents = {}
for s in ("test", "dev", "train"):
    keep = []
    for n, x in enumerate(S[s]):
        t = norm(" ".join(x["tokens"]))
        if not t or t in seen or (s != "test" and t in bench): continue
        seen.add(t); keep.append(n)
    m[s] = keep; sents[s] = {norm(" ".join(S[s][n]["tokens"])) for n in keep}
save("skillspan_dedup_line_numbers", m); rep["skillspan"] = dict(before=before, after={s: len(v) for s, v in m.items()}, overlap={f"{a}-{b}": len(sents[a] & sents[b]) for a, b in itertools.combinations(sents, 2)}, train_overlap_with_esco_linking_test=len(sents["train"] & bench))

# 4. WorkBench: split by base template, never by task.
rows = [(os.path.basename(f).split("_tasks")[0], n, x["base_template"]) for f in sorted(glob.glob(os.path.join(RAW, "workbench/data/processed/tasks_and_outcomes/*.csv"))) for n, x in enumerate(csv.DictReader(open(f, encoding="utf-8")))]
t = sorted({(a, b) for a, _, b in rows}); random.Random(SEED).shuffle(t); n = len(t); part = {x: ("test" if i < .5 * n else "dev" if i < .7 * n else "train") for i, x in enumerate(t)}; m = defaultdict(list)
for a, i, b in rows: m[part[(a, b)]].append(f"{a}:{i}")
save("workbench_template_disjoint", m); rep["workbench"] = dict(tasks={a: len(b) for a, b in m.items()}, templates=dict(Counter(part.values())))
json.dump(rep, open(os.path.join(OUT, "_verification.json"), "w"), indent=1); print(json.dumps(rep, indent=1))

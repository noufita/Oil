"""100-item agreement check: 50 candidate relevance + 50 mandate decisions, dev split only, reference labels hidden."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
OUT = DS / "review_queue/agreement_100"


def main():
    r = rng("agreement"); P = {x["profile_id"]: x for x in read_jsonl(cdir("D01") / "custom_profiles.jsonl")}; O = {x["opportunity_id"]: x for x in read_jsonl(cdir("D02") / "custom_opportunities.jsonl")}; M = {x["profile_id"]: x for x in read_jsonl(cdir("D05") / "owner_mandates.jsonl")}
    def strat(rows, key, n):
        by = {}
        for x in rows: by.setdefault(key(x), []).append(x)
        for v in by.values(): r.shuffle(v)
        out = []
        while len(out) < n and any(by.values()):
            for k in sorted(by):
                if by[k] and len(out) < n: out.append(by[k].pop())
        r.shuffle(out); return out
    dev = lambda c, f: [x for x in read_jsonl(cdir(c) / f) if x["provenance"]["split"] == "dev"]
    A = strat(dev("D03", "custom_candidate_relevance.jsonl"), lambda x: x["relevance"], 50); B = strat(dev("D05", "mandate_decisions.jsonl"), lambda x: x["reference"]["action"], 50)
    rows = [("A%02d" % i, "candidate_relevance", O[x["opportunity_id"]]["text"], P[x["profile_id"]]["cv_text"].replace(P[x["profile_id"]]["name"], "[NAME]") + f"\nLanguages: {', '.join(P[x['profile_id']]['languages'])}. Available: {M[x['profile_id']]['availability']['max_weekly_hours']} hours a week.") for i, x in enumerate(A, 1)]
    rows += [("B%02d" % i, "mandate_decision", json.dumps({k: x["mandate"][k] for k in ("goals", "preferred_roles", "unwanted_roles", "availability", "constraints", "information_sharing", "authority")}, indent=0), json.dumps(x["event"], indent=0)) for i, x in enumerate(B, 1)]
    OUT.mkdir(parents=True, exist_ok=True)
    for who in "AB":
        L = rows[:]; rng("order", who).shuffle(L)
        with open(OUT / f"sheet_annotator_{who}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f); w.writerow(["item", "task", "context", "case", "label", "unsure(yes/no)", "comment"]); w.writerows([*x, "", "", ""] for x in L)
    write_json(OUT / "key_do_not_open_before_annotation.json", {**{f"A{i:02d}": dict(record_id=x["record_id"], label=str(x["relevance"])) for i, x in enumerate(A, 1)}, **{f"B{i:02d}": dict(record_id=x["record_id"], label=x["reference"]["action"]) for i, x in enumerate(B, 1)}})


if __name__ == "__main__": main()

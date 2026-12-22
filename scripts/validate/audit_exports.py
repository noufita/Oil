"""Independent check of the export files themselves (what a trainer would really load), not of the processed collections behind them."""
import json, sys, warnings
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "export"))
from common import *
E = DS / "exports"; OUTF = REPORTS / "export_audit_v1_1.json"
KEY = dict(skillspan_bio=lambda r: " ".join(r["tokens"]), custom_cv_offsets=lambda r: r["text"], esco_normalization=lambda r: r["mention"], esco_normalization_arabic=lambda r: r["mention"], custom_structured=lambda r: r["text"], skillspan_posting_skills=lambda r: r["text"],
           talentclef2025_job_titles=lambda r: r["title"], observed_next_act=lambda r: dump([r["role"], r["private_utilities"], r["history"]]), observed_next_act_v1_1=lambda r: dump([r["role"], r["private_utilities"], r["history"]]), offer_response_v1_1=lambda r: dump([r["role"], r["private_utilities"], r["history"]]),
           breakdown_v1_1=lambda r: dump(r["history"]), mandate_and_scenarios=lambda r: dump({k: v for k, v in r["context"].items()}), mandate_and_scenarios_v1_1=lambda r: dump(r["context"]), chat=lambda r: dump([m["content"] for m in r["messages"][:-1]]))
dump = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False)


def main():
    reg, out, F = registry(), {}, defaultdict(dict)
    for p in sorted(E.rglob("*.jsonl*")):
        n, sp = p.name.split(".jsonl")[0].rsplit(".", 1)
        if p.parent.name == "multi_agent_evaluation" or sp not in ("train", "dev"): continue  # corpora, queries and pairs carry no per-row provenance
        F[f"{p.parent.name}/{n}"][sp] = p
    bad = []
    for name, by in F.items():
        R = {sp: read_jsonl(p) for sp, p in by.items()}; src = Counter(); info = dict(rows={s: len(v) for s, v in R.items()})
        for sp, v in R.items():
            for r in v:
                m = r["meta"]; src[(m["source"], m["license"], m["tier"])] += 1; d = reg[m["source"]]["decision"]
                if d != "allow_training": bad.append(f"{name}.{sp}: {m['source']} is {d}")
                if m["license"] != reg[m["source"]]["license_data"]: bad.append(f"{name}.{sp}: licence text differs from the registry")
        info["sources"] = [dict(source=a, licence=b, tier=c, rows=k) for (a, b, c), k in src.items()]
        f = KEY.get(name.split("/")[1])
        if f and len(R) == 2:
            T = {norm(f(r)) for r in R["train"]}; dup = sum(norm(f(r)) in T for r in R["dev"]); rid = {r["meta"]["record_id"] for r in R["train"]} & {r["meta"]["record_id"] for r in R["dev"]}; info["dev_inputs_also_in_train"] = dup; info["shared_records"] = len(rid)
            if (dup or rid) and name.split("/")[1] == "observed_next_act": info["note"] = "V1 file, kept unchanged. Use observed_next_act_v1_1."
            elif dup or rid: bad.append(f"{name}: {dup} dev inputs and {len(rid)} records also in train")
        c = {s: {r["conversation_id"] for r in v if r.get("conversation_id")} for s, v in R.items()}
        if len(c) == 2 and c["train"] & c["dev"]: bad.append(f"{name}: conversations in both splits")
        if any("person_overlap" in r for v in R.values() for r in v[:1]): info["dev_rows_with_a_train_person"] = sum(r["person_overlap"] for r in R["dev"])
        if any("instructs_agent" in dump(r["context"]) for v in R.values() for r in v if "context" in r): info["answer_field_in_input"] = "instructs_agent"
        out[name] = info
    # people in both splits, counted from the processed files
    P = {}
    for f in ("ami_meetings", "icsi_meetings"):
        w = defaultdict(set)
        for m in read_jsonl(cdir("D06") / f"{f}.jsonl.gz"):
            for a in m["acts"]: w[a["person_id"]].add(m["provenance"]["split"])
        P[f] = dict(people=len(w), in_two_splits=sum(len(v) > 1 for v in w.values()))
    w = defaultdict(set)
    for r in read_jsonl(cdir("D06") / "jobinterview.jsonl.gz"):
        if r["provenance"]["split"] != "excluded" and not r["provenance"]["exclusion_reason"]:
            for q in r["participants"]: w[q["person_id"]].add(r["provenance"]["split"])
    P["jobinterview"] = dict(people=len(w), in_two_splits=sum(len(v) > 1 for v in w.values()))
    P["casino"] = json.loads((E / "export_statistics_v1_1.json").read_text())["casino_participants"]
    strict = read_jsonl(E / "dialogue_act_classification/icsi_speaker_disjoint.dev.jsonl.gz")
    if any(r.get("speaker_in_train") for r in strict): bad.append("icsi_speaker_disjoint still holds a train speaker")
    write_json(OUTF, dict(result="PASS" if not bad else "FAIL", violations=sorted(set(bad)), people=P, exports=out)); print("PASS" if not bad else "FAIL", len(out), "exports", sorted(set(bad))[:10]); print(json.dumps(P, indent=1)); print({k: (v.get("dev_inputs_also_in_train"), v.get("answer_field_in_input"), v.get("dev_rows_with_a_train_person")) for k, v in out.items()})
    return not bad


if __name__ == "__main__": sys.exit(not main())

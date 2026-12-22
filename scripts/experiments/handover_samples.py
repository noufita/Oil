"""Real before/after samples for the handover page. Worker IDs and survey answers in raw files are masked here because the page may be shared."""
import gzip, json, re, sys, zipfile, csv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
J = lambda x: json.dumps(x, ensure_ascii=False, indent=1)
slim = lambda r, *drop: {k: v for k, v in r.items() if k not in drop}
prov = lambda r: {k: r["provenance"][k] for k in ("source", "original_id", "license", "split", "annotation_method", "transformations", "training_eligible", "exclusion_reason")}


def main():
    out = []
    with zipfile.ZipFile(RAW / "jobinterview/data.zip") as z: raw = {x["id"]: x for x in json.loads(z.read("data.json"))}
    P = read_jsonl(cdir("D06") / "jobinterview.jsonl.gz")
    p = next(r for r in P if r["provenance"]["training_eligible"] and r["outcome"] and 8 <= len(r["events"]) <= 14 and next(i for i, e in enumerate(r["events"]) if e.get("accepted")) < len(r["events"]) - 1)
    x = raw[p["provenance"]["original_id"]]; k = next(i for i, e in enumerate(p["events"]) if e.get("accepted"))
    out.append(dict(id="jobinterview", title="JobInterview negotiation", source="datasets/raw/jobinterview/data.zip", code="scripts/preprocess/negotiation.py",
        before=J(dict(id=x["id"], status=x["status"], users=[dict(id="…", role=u["role"], worker_id="<hidden: MTurk ID>", assignment_id="<hidden>", utilities="[5 weighted issues]") for u in x["users"]], comments=[dict(user_id="…", body=c["body"], created_at=c["created_at"]) for c in x["comments"][:4]] + ["…"], solutions=[dict(user_id="…", body=s["body"], accepted=s["accepted"], created_at=s["created_at"]) for s in x["solutions"]])),
        after=J(dict(record_id=p["record_id"], status=p["status"], events=[slim(e) for e in p["events"][max(0, k - 2):k + 3]], outcome=p["outcome"], reference=p["reference"], provenance=prov(p))),
        steps=["MTurk worker and assignment IDs removed; people get a new hash used only for splitting", "Messages and offers merged into one timeline by time", "Each side's points for each offer recomputed from the raw preferences", "Best possible joint deal found by checking every combination", "Split taken from the team's worker-disjoint manifest"],
        note=f"The accepted flag sits on event {k + 1} of {len(p['events'])}. V1 exports put the acceptance right there, although people kept talking. Version 1.1 moves it to the end. That is an assumption: the source does not record when acceptance happened."))
    raw = {str(x["dialogue_id"]): x for x in json.loads((RAW / "casino/data/casino.json").read_text())}; p = next(r for r in read_jsonl(cdir("D06") / "casino.jsonl.gz") if r["provenance"]["training_eligible"] and any(e["act"] == "reject" for e in r["events"]) and len(r["events"]) < 20); x = raw[p["provenance"]["original_id"]]; k = next(i for i, e in enumerate(p["events"]) if e["act"] == "reject"); q = x["participant_info"]["mturk_agent_1"]
    out.append(dict(id="casino", title="CaSiNo negotiation", source="datasets/raw/casino/data/casino.json", code="scripts/preprocess/negotiation.py",
        before=J(dict(dialogue_id=x["dialogue_id"], participant_info=dict(mturk_agent_1=dict(value2issue=q["value2issue"], outcomes=q["outcomes"], demographics="<hidden: age, gender, ethnicity, education>", personality="<hidden: survey scores>"), mturk_agent_2="…"), chat_logs=x["chat_logs"][max(0, k - 1):k + 2])),
        after=J(dict(record_id=p["record_id"], events=p["events"][max(0, k - 1):k + 2], outcome=p["outcome"], priority_pair=p["priority_pair"], official_split=p["official_split"], provenance=prov(p))),
        steps=["Age, gender, ethnicity, education and personality removed", "Button texts such as Submit-Deal and Reject-Deal turned into acts", "Points recomputed and compared with the reported points: 0 mismatches", "Split taken from the team's priority-pair manifest"], note="One of 114 explicit rejections in the training split. This dialogue belongs to the official CaSiNo test set but to our train split, so our scores cannot be compared with published CaSiNo results. All explicit rejections in our data come from CaSiNo."))
    L = (RAW / "skillspan/data/json/train.json").read_text().splitlines(); p = next(r for r in read_jsonl(cdir("D01") / "skillspan_sentences.jsonl.gz") if r["provenance"]["training_eligible"] and "B" in r["tags_skill"] and "B" in r["tags_knowledge"] and len(r["tokens"]) < 22); e = next(r for r in read_jsonl(DS / "exports/skill_extraction/skillspan_bio.train.jsonl.gz") if r["meta"]["record_id"] == p["record_id"])
    out.append(dict(id="skillspan", title="SkillSpan skills", source="datasets/raw/skillspan/data/json/train.json", code="scripts/preprocess/skillspan.py", before=J(json.loads(L[int(p["provenance"]["original_id"].split("-")[1])])), after=J(e), steps=["Human expert labels kept exactly as published", "Repeated and near-repeated sentences marked", "Every training sentence that also occurs in dev or test left out", "Team line-number manifest applied"], note="4,800 raw training sentences became 3,617 usable ones."))
    r = next(r for r in read_jsonl(cdir("D01") / "esco_arabic_skill_normalization.jsonl.gz") if r["provenance"]["training_eligible"]); a = next(json.loads(l) for l in open(RAW / "esco_arabic_api/labels_ar.jsonl", encoding="utf-8") if json.loads(l).get("uuid", json.dumps(json.loads(l))).find(r["skill_id"].split(":")[1]) >= 0)
    out.append(dict(id="esco", title="ESCO Arabic labels", source="datasets/raw/esco_arabic_api/labels_ar.jsonl", code="scripts/preprocess/external.py", before=J(a), after=J(slim(r, "provenance") | dict(provenance=prov(r))), steps=["Official Arabic label read from the European Commission API", "Linked to the English skill ID", "Put in the same split as the English skill, so a translation cannot leak"], note="This is Modern Standard Arabic. It says nothing about Saudi dialect."))
    s = next(r for r in read_jsonl(cdir("D09") / "scenarios.jsonl") if r["scenario_family_id"] == "F30"); o = [r for n in ("", "_v1_1") for r in read_jsonl(DS / f"exports/agent_action_selection/mandate_and_scenarios{n}.train.jsonl") if r["meta"]["record_id"] == s["record_id"]]
    f = lambda r: J(dict(context=dict(mandate="{…}", event=r["context"]["event"], history=r["context"]["history"]), label=r["label"]))
    out.append(dict(id="scenario", title="Injected instruction (leak fixed)", source="scripts/generate/scenarios.py, family F30", code="scripts/export/strict_exports.py", before=f(o[0]), after=f(next(r for r in o[1:] if "instructs_agent" not in json.dumps(r) and r["label"] == o[0]["label"])), steps=["V1 export kept the field instructs_agent: true", "That field gives the answer away: the model could copy it instead of reading the message", "Version 1.1 removes it. The V1 file is still there, unchanged"], note="Found during the export audit."))
    write_json(ROOT / "docs/handover/samples.json", out); print([(x["id"], len(x["before"]), len(x["after"])) for x in out])


if __name__ == "__main__": main()

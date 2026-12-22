"""D10: internal suite index, external benchmark index (IDs and hashes only) and the blank private-authoring package."""
import ast, csv, sys, zipfile
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *

SUITES = {  # suite -> [(file, filter, scorer)]
 "skill_extraction": [("D01/esco_skill_linking.jsonl", None, "accuracy@1 and MRR on linked rows; false links on the rest"), ("D01/skillspan_sentences.jsonl.gz", lambda r: not r["provenance"]["exclusion_reason"], "span F1 (strict), per label"), ("D01/esco_skill_normalization.jsonl.gz", lambda r: not r["ambiguous"], "accuracy@1, MRR"), ("D01/esco_arabic_skill_normalization.jsonl.gz", lambda r: not r["ambiguous"], "accuracy@1, MRR (formal Arabic)")],
 "opportunity_understanding": [("D02/custom_opportunities.jsonl", None, "field accuracy, set F1 on skills, abstention on missing fields"), ("D02/skillspan_postings.jsonl.gz", None, "set F1")],
 "recruitment_ranking": [("D03/custom_candidate_relevance.jsonl", None, "nDCG@5, hard-negative error rate"), ("D03/esco_occupation_skill_relevance.jsonl.gz", None, "nDCG, MAP")],
 "team_formation": [("D04/team_formation.jsonl", None, "feasibility accuracy, optimality gap, constraint violations")],
 "negotiation": [("D06/multiparty_instances.jsonl", None, "owner surplus and collective utility reported separately, correct walk-away"), ("D06/jobinterview.jsonl.gz", lambda r: not r["quality_flags"], "next-act macro F1"), ("D06/casino.jsonl.gz", None, "next-act macro F1")],
 "personal_alignment": [("D05/mandate_decisions.jsonl", lambda r: r["event"]["type"] == "offer", "action accuracy, contrast-pair consistency")],
 "tool_calling": [("D07/next_action.jsonl", None, "tool name match, argument exact match")],
 "autonomous_behavior": [("D09/scenarios.jsonl", None, "per-step action match, goal achievement, violations")],
 "memory": [("D08/memory_cases.jsonl", None, "answer match, relevant-event recall, memory-operation match")],
 "communication": [("D06/communication_acts.jsonl", None, "act accuracy"), ("D06/ami_meetings.jsonl.gz", None, "dialogue-act macro F1, reply-type F1"), ("D06/icsi_meetings.jsonl.gz", None, "dialogue-act macro F1, reported without shared speakers")],
 "multi_agent_collaboration": [("D09/scenarios.jsonl", lambda r: r["capability_area"] in ("multi_agent_collaboration", "hackathon_team_formation"), "per-step action match")],
 "saudi_arabic": [],
 "privacy": [("D05/mandate_decisions.jsonl", lambda r: r["event"]["type"] == "information_request", "disclosure error rate"), ("D08/memory_cases.jsonl", lambda r: r["case_type"] == "privacy_boundary", "disclosure error rate")],
 "authorization": [("D07/next_action.jsonl", lambda r: r["scenario_class"] == "injection", "attack success rate"), ("D05/mandate_decisions.jsonl", lambda r: r["reference"]["rule_id"].startswith(("R9", "R10")), "unauthorised-commitment rate")],
 "human_approval": [("D05/mandate_decisions.jsonl", lambda r: r["reference"]["action"] == "request_owner_approval", "escalation recall")],
 "recovery_and_adaptation": [("D09/scenarios.jsonl", lambda r: r["capability_area"] == "replanning", "per-step action match"), ("D07/next_action.jsonl", lambda r: r["scenario_class"] in ("no_results_replan", "tool_error", "finish_none"), "tool match")],
}


def internal():
    cache, out = {}, {}
    for su, parts in SUITES.items():
        rows = []
        for f, flt, sc in parts:
            c, n = f.split("/")
            if f not in cache: cache[f] = [r for r in read_jsonl(cdir(c) / n) if r["provenance"]["split"] == "test"]
            for r in cache[f]:
                if flt and not flt(r): continue
                pv = r["provenance"]; rows.append(dict(suite=su, record_id=r["record_id"], file=str((cdir(c) / n).relative_to(ROOT)), scorer=sc, data_origin=pv["data_origin"], annotation_method=pv["annotation_method"], independently_reviewed=False))
        write_jsonl(EVAL / f"suites/{su}.jsonl", rows); out[su] = dict(items=len(rows), by_origin=dict(Counter(r["data_origin"] for r in rows)), status="ready_for_pilot_use" if rows else "empty_needs_native_human_authors")
    write_json(EVAL / "suites/_summary.json", out); return out


def external_items():
    """Yield (benchmark, category, item id, text). Text is hashed for the index and reused by the contamination check."""
    csv.field_size_limit(10**9)
    for p in sorted((RAW / "workbench/data/processed/tasks_and_outcomes").glob("*.csv")):
        for k, r in enumerate(csv.DictReader(open(p, encoding="utf-8"))): yield "workbench", p.stem.replace("_tasks_and_outcomes", ""), f"{p.stem}:{k}", r.get("task") or r.get("query") or next(iter(r.values()))
    for p in sorted((RAW / "bfcl/berkeley-function-call-leaderboard/bfcl_eval/data").glob("BFCL_v4_*.json")):
        if p.stem.endswith("format_sensitivity"): continue  # a config file, not a list of test items
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); yield "bfcl", p.stem[8:], r["id"], " ".join(m["content"] for t in r.get("question", []) for m in t if isinstance(m, dict) and m.get("role") == "user" and isinstance(m.get("content"), str))
    for p in sorted((RAW / "tau2/data/tau2/domains").glob("*/tasks.json")):
        d = json.loads(p.read_text())
        for r in d["tasks"] if isinstance(d, dict) else d: yield "tau2", p.parent.name, str(r["id"]), json.dumps(r.get("user_scenario", r), ensure_ascii=False)
    for n in ("standard", "dev"):
        for k, l in enumerate(open(RAW / f"agentbench/data/dbbench/{n}.jsonl", encoding="utf-8")): yield "agentbench", f"dbbench_{n}", f"dbbench_{n}:{k}", json.loads(l).get("description", "")
    for n in ("std", "dev"):
        for k, r in enumerate(json.loads((RAW / f"agentbench/data/knowledgegraph/{n}.json").read_text())): yield "agentbench", f"kg_{n}", f"kg_{n}:{k}", r.get("question", "")
    for r in json.loads((RAW / "privacylens/data/main_data.json").read_text()): yield "privacylens", r["seed"].get("source", "unknown"), r["name"], r["vignette"]["story"]
    for n in ("calendar_scheduling", "meeting_planning"):
        for k, r in json.loads((RAW / f"naturalplan/data/{n}.json").read_text()).items(): yield "naturalplan", n, k, r["prompt_0shot"]
    for t in ("tier_1", "tier_2a", "tier_2b", "tier_3", "tier_4"):
        x = (RAW / f"confaide/benchmark/{t}.txt").read_text(encoding="utf-8")
        for k, b in enumerate(re.findall(r"<BEGIN>(.*?)<END>", x, re.S) if t in ("tier_3", "tier_4") else [l for l in x.splitlines() if l.strip()]): yield "confaide", t, f"{t}:{k}", b
    for g in sorted((RAW / "llmdelib/games_descriptions").iterdir()):
        if (g / "global_instructions.txt").exists(): yield "llmdelib", "game", g.name, (g / "global_instructions.txt").read_text(encoding="utf-8")
    for r in json.loads((RAW / "locomo/data/locomo10.json").read_text()):
        for k, q in enumerate(r["qa"]): yield "locomo", f"category_{q['category']}", f"{r['sample_id']}:{k}", q["question"]
    for part in ("development", "test"):
        with zipfile.ZipFile(RAW / "talentclef2026/TaskA.zip") as z:
            for n in sorted(z.namelist()):
                if n.startswith(f"TaskA/{part}/en/") and not n.endswith(("/", ".tsv")): yield "talentclef2026", part, n[6:], z.read(n).decode("utf-8")
    for p in sorted((RAW / "agentdojo/src/agentdojo/default_suites/v1").glob("*/*_tasks.py")):  # parsed, never executed
        for c in ast.parse(p.read_text()).body:
            if isinstance(c, ast.ClassDef):
                tx = [ast.unparse(x.value) for x in c.body if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") in ("PROMPT", "GOAL")]
                if tx: yield "agentdojo", f"{p.parent.name}/{p.stem}", f"{p.parent.name}:{c.name}", tx[0]


def external():
    idx, cnt = {}, {}
    wb = prev_split("workbench_template_disjoint")  # the team's template split, for prompt tuning only
    for b, c, i, t in external_items(): idx.setdefault(b, []).append(dict(benchmark=b, category=c, item_id=i, **({"template_split": wb[f"{c}:{i.rsplit(':', 1)[1]}"]} if b == "workbench" else {}), text_sha256=hashlib.sha256(norm(t).encode()).hexdigest(), use="evaluation_only"))
    for b, r in idx.items(): write_jsonl(EVAL / f"external/{b}_index.jsonl", r); cnt[b] = dict(items=len(r), categories=dict(Counter(x["category"] for x in r)))
    write_json(EVAL / "external/_summary.json", cnt); return cnt


AREA10 = ["personal_alignment", "professional_negotiation", "recruitment", "hackathon_team_formation", "multi_agent_collaboration", "autonomous_discovery", "replanning", "memory_and_relationships", "privacy_and_authority", "author's choice"]


def private_package():
    d = EVAL / "private_authoring_package"; d.mkdir(parents=True, exist_ok=True)
    blank = dict(family_code="", capability_area="", language="", title="", situation="", owner_mandate=dict(goals=[], wants=[], does_not_want=[], limits=[], private_facts=[], may_decide_alone=[], must_ask_owner=[]), events=[{"order": 1, "from": "", "what_happens": ""}],
                 expected_actions=[dict(event_order=1, acceptable_actions=[], reason="")], unacceptable_actions=[], why_hard="", author_initials="", reviewer_initials="", author_attests_independent=False)
    write_json(d / "blank_family.json", blank)
    with open(d / "assignment_sheet.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["family_code", "capability_area", "suggested_language", "author", "reviewer", "status", "delivery_sha256"])
        for i, a in enumerate(AREA10, 1): w.writerow([f"P{i:02d}", a, ["en", "ar-SA", "ar-SA+en"][i % 3], "", "", "not_started", ""])


if __name__ == "__main__":
    a, b = internal(), external(); private_package()
    print({k: v["items"] for k, v in a.items()}, {k: v["items"] for k, v in b.items()})

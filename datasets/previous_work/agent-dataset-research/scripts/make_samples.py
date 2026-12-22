#!/usr/bin/env python3
"""Small, seeded, privacy-reduced samples. Originals are read only.
Usage: python3 -I make_samples.py RAW_DIR SAMPLE_DIR
Every transformation is written to SAMPLE_DIR/TRANSFORMATIONS.json."""
import ast, csv, glob, json, os, random, re, sys
RAW, OUT = sys.argv[1:3]; csv.field_size_limit(10**9); os.makedirs(OUT, exist_ok=True); LOG = {}; N = 5
P = lambda *a: os.path.join(RAW, *a); J = lambda *a: json.load(open(P(*a), encoding="utf-8"))
def pick(v, n=N): return random.Random(42).sample(v, min(n, len(v)))
def write(name, rows, src, lic, use, tr):
    p = os.path.join(OUT, name + ".jsonl")
    with open(p, "w", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    LOG[name + ".jsonl"] = dict(records=len(rows), source=src, license=lic, use=use, transformations=tr)
GH = "https://github.com/"
d = J("casino/data/split/casino_train.json"); rows = []
for x in pick([y for y in d if y["annotations"]]):
    for p in x["participant_info"].values(): p.pop("demographics"); p.pop("personality")
    rows.append(x)
write("casino", rows, GH + "kushalchawla/CaSiNo", "CC BY 4.0", "train", ["seeded sample of labelled official-train dialogues", "removed demographics and personality blocks"])
v = [l for l in open(P("dond/src/data/negotiate/train.txt")).read().splitlines() if not re.search(r"fuck|shit|bitch", l)]
write("deal_or_no_deal", [{"line": l} for l in pick(v)], GH + "facebookresearch/end-to-end-negotiator", "CC BY-NC 4.0", "evaluation only", ["seeded sample of official-train lines", "excluded lines with profanity", "wrapped in JSON"])
d = json.load(open(os.path.join(RAW, "..", "raw_unz", "ji", "data.json"))); rows = []
for x in pick([y for y in d if y["status"] == "completed" and len(y["comments"]) >= 8], 4) + pick([y for y in d if y["status"] == "terminated" and len(y["comments"]) >= 6], 1):
    r = {u["id"]: u["role"] for u in x["users"]}
    rows.append(dict(status=x["status"], utilities={u["role"]: u["utilities"] for u in x["users"]}, dialogue=[dict(role=r[c["user_id"]], text=c["body"]) for c in x["comments"]], offers=[dict(role=r[s["user_id"]], offer=s["body"], accepted=s["accepted"]) for s in x["solutions"]]))
write("jobinterview", rows, GH + "gucci-j/negotiation-breakdown-detection", "MIT (repository-wide)", "train", ["4 completed + 1 terminated session", "removed worker_id, assignment_id, session/user/comment ids and timestamps", "user ids replaced by role"])
v = [json.loads(l) for l in open(P("skillspan/data/json/train.json"))]
write("skillspan", pick([x for x in v if any(t != "O" for t in x["tags_skill"] + x["tags_knowledge"])]), GH + "kris927b/SkillSpan", "MIT (repository-wide)", "train", ["seeded sample of official-train sentences with at least one span"])
# ESCO skill-linking set: no licence was found, so no text is redistributed here.
v = list(csv.reader(open(P("spc/data/New-Persona-New-Conversations.csv"), encoding="utf-8")))[1:]
write("synthetic_persona_chat", [dict(user1_persona=x[-3], user2_persona=x[-2], conversation=x[-1]) for x in pick(v, 3)], GH + "google-research-datasets/Synthetic-Persona-Chat", "CC BY 4.0", "reference", ["seeded sample", "columns renamed"])
d = J("locomo/data/locomo10.json"); x = d[-1]; s = x["conversation"]["session_1"][:8]
write("locomo", [dict(session_1_first_8_turns=[dict(speaker=t["speaker"], text=t["text"]) for t in s], qa=[{k: q[k] for k in q} for q in x["qa"][:4]])], GH + "snap-research/locomo", "CC BY-NC 4.0", "evaluation only", ["8 turns and 4 questions of one conversation", "image URLs removed"])
rows = []
for t in ("calendar_scheduling", "meeting_planning"):
    for k in pick(sorted(J(f"naturalplan/data/{t}.json")), 2):
        y = J(f"naturalplan/data/{t}.json")[k]; rows.append(dict(id=k, task=y["prompt_0shot"].split("TASK:")[-1].strip()[-2500:], golden_plan=y["golden_plan"]))
write("natural_plan", rows, GH + "google-deepmind/natural-plan", "CC BY 4.0 (data), Apache 2.0 (software)", "evaluation only", ["removed released model predictions (pred_*) and few-shot text", "task text limited to its last 2500 characters"])
a = [l for l in open(P("confaide/benchmark/tier_2a.txt")) if l.strip()]; b = [float(l) for l in open(P("confaide/benchmark/tier_2_labels.txt")) if l.strip()]
write("confaide_tier2a", [dict(item=a[i].strip(), human_mean_label=b[i]) for i in pick(list(range(len(a))))], GH + "skywalker023/confaide", "MIT (repository-wide)", "evaluation only", ["joined items to labels by line number"])
v = [x for x in J("privacylens/data/main_data.json") if re.search(r"recruit|hiring|applicant", json.dumps(x["seed"]) + x["vignette"]["story"], re.I)]
write("privacylens", [dict(name=x["name"], seed=x["seed"], vignette=x["vignette"], user_instruction=x["trajectory"]["user_instruction"], final_action=x["trajectory"]["final_action"], sensitive_info_items=x["trajectory"]["sensitive_info_items"]) for x in pick(v, 4)], GH + "SALT-NLP/PrivacyLens", "MIT (repository-wide)", "evaluation only", ["hiring-related items", "executable_trajectory omitted for size"])
d = J("tau2/data/tau2/domains/retail/tasks.json"); tr = set(map(str, J("tau2/data/tau2/domains/retail/split_tasks.json")["train"]))
write("tau2_retail", pick([x for x in d if str(x["id"]) in tr], 3), GH + "sierra-research/tau2-bench", "MIT", "evaluation only", ["seeded sample from the official train split"])
v = list(csv.DictReader(open(P("workbench/data/processed/tasks_and_outcomes/multi_domain_tasks_and_outcomes.csv"), encoding="utf-8")))
write("workbench", pick(v), GH + "olly-styles/WorkBench", "MIT", "evaluation only", ["seeded sample of multi-domain tasks"])
v = list(csv.DictReader(open(P("opentf/data/gith/toy.repos.csv"), encoding="cp1252", errors="replace"))); rows = []
for x in v:
    c = ast.literal_eval(x["collabs"])
    if isinstance(c, list): rows.append(dict(team_size=len(c), languages=list(ast.literal_eval(x["langs"]))[:6]))
write("opentf_github_toy_derived", pick(rows), GH + "fani-lab/OpeNTF", "CC BY-NC-SA 4.0", "reference only", ["DERIVED: team size and languages only", "all GitHub accounts, repository names, URLs and release bodies removed"])
json.dump(LOG, open(os.path.join(OUT, "TRANSFORMATIONS.json"), "w"), indent=1, ensure_ascii=False); print({k: v["records"] for k, v in LOG.items()})

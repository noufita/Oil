"""Model-specific exports. Only train/dev rows pass through here; test rows are reachable via evaluation/suites.

Tiers:  approved = licensed human or taxonomy data
        pilot    = synthetic rows whose labels come from rules or an optimiser and still await human review"""
import csv, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
OUT = DS / "exports"
STATS = {}


def rows(f, keep=lambda r: True):
    """Rows usable for training (train) or model selection (dev)."""
    c, n = f.split("/")
    for r in read_jsonl(cdir(c) / n):
        p = r["provenance"]
        if keep(r) and (p["training_eligible"] if p["split"] == "train" else p["split"] == "dev" and p["exclusion_reason"] is None):
            yield p["split"], r


def tier(r): return "pilot" if r["provenance"]["source"] == "pmad_custom" else "approved"
def tag(r, **k): return dict(k, meta=dict(record_id=r["record_id"], source=r["provenance"]["source"], license=r["provenance"]["license"], label_origin=r["provenance"]["annotation_method"], tier=tier(r)))


def save(task, name, items, gz=False):
    by = {"train": [], "dev": []}
    for sp, x in items: by[sp].append(x)
    for sp, x in by.items():
        write_jsonl(OUT / task / f"{name}.{sp}.jsonl{'.gz' if gz else ''}", x); STATS.setdefault(task, {}).setdefault(name, {})[sp] = len(x)
    return by


def negotiation():
    def ctx(e):
        if e["act"] == "message": return dict(speaker=e["speaker"], act="message", text=e["text"])
        return dict(speaker=e["speaker"], act=e["act"], **({"offer": e["offer"]} if "offer" in e else {}))
    for f, src in (("D06/jobinterview.jsonl.gz", "jobinterview"), ("D06/casino.jsonl.gz", "casino")):
        for sp, r in rows(f):
            ev = []
            for e in r["events"]:  # JobInterview records acceptance as a flag on the offer; make it an explicit act
                ev.append(ctx(e))
                if e.get("accepted"): ev.append(dict(speaker=next(p["role"] for p in r["participants"] if p["role"] != e["speaker"]), act="accept"))
            for k in range(1, len(ev)):
                me = next(p for p in r["participants"] if p["role"] == ev[k]["speaker"])
                yield sp, tag(r, conversation_id=r["conversation_id"], turn=k, role=me["role"], private_utilities=me["private_utilities"], history=ev[max(0, k - 8):k], label=ev[k]["act"], label_offer=ev[k].get("offer"), label_meaning="observed human act, not an optimal act")


def dump(x): return json.dumps(x, ensure_ascii=False)


def sft():
    tools = {t["function"]["name"]: t for t in json.loads((cdir("D07") / "tool_registry.json").read_text())}
    for sp, r in rows("D07/next_action.jsonl"):
        a = r["reference_action"]
        yield sp, tag(r, task="tool_calling", tools=[tools[t] for t in r["tools"]], messages=r["messages"] + [dict(role="assistant", content=None, tool_calls=[dict(id="call_next", type="function", function=dict(name=a["name"], arguments=dump(a["arguments"])))])])
    for sp, r in rows("D05/mandate_decisions.jsonl"):
        yield sp, tag(r, task="mandate_decision", tools=None, messages=[dict(role="system", content="You act for one owner. Choose the next action from: accept, decline, counter_offer, ask_clarification, request_owner_approval, share_information, refuse_share. Answer in JSON with action, args and justification."),
            dict(role="user", content=dump(dict(mandate={k: r["mandate"][k] for k in ("goals", "preferred_roles", "unwanted_roles", "availability", "constraints", "information_sharing", "authority")}, skills=r["skills"], event=r["event"]))), dict(role="assistant", content=dump({k: r["reference"][k] for k in ("action", "args", "justification")}))])
    for sp, r in rows("D02/custom_opportunities.jsonl"):
        yield sp, tag(r, task="opportunity_extraction", tools=None, messages=[dict(role="system", content="Extract the opportunity as JSON. Use null for facts the text does not state, and list missing or contradictory fields."), dict(role="user", content=r["text"]), dict(role="assistant", content=dump(r["labels"]))])
    for sp, r in rows("D08/memory_cases.jsonl"):
        yield sp, tag(r, task="memory_reasoning", tools=None, messages=[dict(role="system", content="Answer from the event log. Newer owner statements replace older ones, expired facts do not count, confidential facts stay private. Answer in JSON."), dict(role="user", content=dump(dict(current_day=r["current_day"], events=r["events"], query=r["query"]))), dict(role="assistant", content=dump(r["reference"]))])


def action_selection():
    for sp, r in rows("D05/mandate_decisions.jsonl"): yield sp, tag(r, context=dict(mandate=r["mandate"], event=r["event"], history=[]), label=r["reference"]["action"], contrast_pair_id=r["contrast_pair_id"])
    ref = {r["scenario_id"]: {l["event_id"]: l["action"] for l in r["labels"]} for r in read_jsonl(cdir("D09") / "reference_actions.jsonl")}
    for sp, r in rows("D09/scenarios.jsonl"):
        for k, e in enumerate(r["events"]):
            L = ref[r["scenario_id"]]; yield sp, tag(r, context=dict(mandate=r["owner_mandate"], event=e, history=[dict(event=x, action=L[x["event_id"]]) for x in r["events"][:k]]), label=L[e["event_id"]], scenario_family_id=r["scenario_family_id"], contrast_pair_id=None)


def ranking():
    d = OUT / "recruitment_ranking"; prof = {r["profile_id"]: r for r in read_jsonl(cdir("D01") / "custom_profiles.jsonl")}; opp = {r["opportunity_id"]: r for r in read_jsonl(cdir("D02") / "custom_opportunities.jsonl")}
    J = {"train": [], "dev": []}
    for sp, r in rows("D03/custom_candidate_relevance.jsonl"): J[sp].append(r)
    for sp, L in J.items():
        q, c = sorted({r["query_id"] for r in L}), sorted({r["profile_id"] for r in L})
        # The ranker sees the mandate's hours because the rubric uses them; names stay out of the corpus.
        mand = {r["profile_id"]: r for r in read_jsonl(cdir("D05") / "owner_mandates.jsonl")}
        write_jsonl(d / f"custom.{sp}.queries.jsonl", [dict(query_id=i, text=opp[i]["text"]) for i in q])
        write_jsonl(d / f"custom.{sp}.corpus.jsonl", [dict(doc_id=i, text=prof[i]["cv_text"].replace(prof[i]["name"], "[NAME]"), languages=prof[i]["languages"], max_weekly_hours=mand[i]["availability"]["max_weekly_hours"]) for i in c])
        with open(d / f"custom.{sp}.qrels.tsv", "w") as f:
            for r in L: f.write(f"{r['query_id']}\t0\t{r['profile_id']}\t{r['relevance']}\n")
        by = {}
        for r in L: by.setdefault(r["query_id"], []).append(r)
        pairs = [dict(query_id=i, positive=a["profile_id"], negative=b["profile_id"], hard_negative=b["hard_negative"], grade_gap=a["relevance"] - b["relevance"]) for i, v in by.items() for a in v for b in v if a["relevance"] >= 2 and b["relevance"] < a["relevance"]]
        write_jsonl(d / f"custom.{sp}.pairs.jsonl", pairs); STATS.setdefault("recruitment_ranking", {}).setdefault("custom_judgements", {})[sp] = len(L); STATS["recruitment_ranking"].setdefault("custom_pairs", {})[sp] = len(pairs)
    save("recruitment_ranking", "esco_occupation_skill", ((sp, tag(r, query_id=r["query_id"], query=r["query"], aliases=r["query_aliases"], essential=r["essential_skill_ids"], optional=r["optional_skill_ids"])) for sp, r in rows("D03/esco_occupation_skill_relevance.jsonl.gz")), gz=True)


def talentclef():
    d = OUT / "recruitment_ranking"; st = STATS["recruitment_ranking"]  # development only: Task A has no training set
    for lang in ("en", "es"):
        D = [r for _, r in rows("D03/talentclef2026_taskA_documents.jsonl.gz", lambda r: r["language"] == lang)]; Q = [r for _, r in rows("D03/talentclef2026_taskA_queries.jsonl", lambda r: r["language"] == lang)]
        for k, n in (("job", "queries"), ("cv", "corpus")): write_jsonl(d / f"talentclef2026_taskA_{lang}.dev.{n}.jsonl.gz", [tag(r, id=r["official_id"], text=r["text"]) for r in D if r["document_type"] == k])
        (d / f"talentclef2026_taskA_{lang}.dev.qrels.tsv").write_text("".join(f"{q['official_query_id']}\t0\t{x}\t1\n" for q in Q for x in q["relevant_document_ids"])); st[f"talentclef2026_taskA_{lang}"] = dict(train=0, dev=sum(len(q["relevant_document_ids"]) for q in Q), dev_queries=len(Q))
    write_jsonl(d / "talentclef2026_taskB.dev.jsonl.gz", [tag(r, query_id=r["official_query_id"], query=r["query"], graded_skill_ids=r["graded_skill_ids"]) for _, r in rows("D03/talentclef2026_taskB_validation.jsonl.gz")])
    save("recruitment_ranking", "talentclef2025_job_titles", ((sp, tag(r, title=r["title"], matching_titles=r["matching_titles"])) for sp, r in rows("D03/talentclef2025_title_matching.jsonl.gz")), gz=True)


def main():
    save("skill_extraction", "skillspan_bio", ((sp, tag(r, tokens=r["tokens"], tags_skill=r["tags_skill"], tags_knowledge=r["tags_knowledge"])) for sp, r in rows("D01/skillspan_sentences.jsonl.gz")), gz=True)
    save("skill_extraction", "custom_cv_offsets", ((sp, tag(r, text=r["cv_text"], entities=r["skill_mentions"])) for sp, r in rows("D01/custom_profiles.jsonl")))
    save("skill_extraction", "esco_normalization", ((sp, tag(r, mention=r["mention"], skill_id=r["skill_id"], skill_label=r["skill_label"])) for sp, r in rows("D01/esco_skill_normalization.jsonl.gz")), gz=True)
    save("opportunity_extraction", "custom_structured", ((sp, tag(r, text=r["text"], target=r["labels"])) for sp, r in rows("D02/custom_opportunities.jsonl")))
    save("opportunity_extraction", "skillspan_posting_skills", ((sp, tag(r, text=r["text"], target=r["labels"])) for sp, r in rows("D02/skillspan_postings.jsonl.gz")), gz=True)
    save("skill_extraction", "esco_normalization_arabic", ((sp, tag(r, mention=r["mention"], skill_id=r["skill_id"], skill_label=r["skill_label"])) for sp, r in rows("D01/esco_arabic_skill_normalization.jsonl.gz")), gz=True)
    write_jsonl(OUT / "skill_extraction/esco_skill_linking.dev.jsonl", [tag(r, sentence=r["sentence"], span=r["span"], link_status=r["link_status"], skill_id=r["skill_id"]) for _, r in rows("D01/esco_skill_linking.jsonl")]); STATS["skill_extraction"]["esco_skill_linking"] = dict(train=0, dev=sum(1 for _ in rows("D01/esco_skill_linking.jsonl")))
    ranking(); talentclef()
    for n, act in (("ami", "act"), ("icsi", "act")):
        b = save("dialogue_act_classification", n, ((sp, tag(r, conversation_id=r["conversation_id"], i=a["i"], speaker=a["speaker"], text=a["text"], label=a[act], professional_act=a["professional_act"], reply_to=a["reply_to"], reply_type=a["reply_type"], **({"speaker_in_train": a["speaker_in_train"]} if sp != "train" and "speaker_in_train" in a else {}))) for sp, r in rows(f"D06/{n}_meetings.jsonl.gz") for a in r["acts"]), gz=True)
        STATS["dialogue_act_classification"][n]["train_professional_acts"] = dict(Counter(x["professional_act"] or "none" for x in b["train"]).most_common())
    b = save("negotiation_action_prediction", "observed_next_act", negotiation(), gz=True); STATS["negotiation_action_prediction"]["train_label_counts"] = dict(Counter(x["label"] for x in b["train"]))
    b = save("agent_action_selection", "mandate_and_scenarios", action_selection()); STATS["agent_action_selection"]["train_label_counts"] = dict(Counter(x["label"] for x in b["train"]))
    b = save("central_llm_sft", "chat", sft()); STATS["central_llm_sft"]["train_task_counts"] = dict(Counter(x["task"] for x in b["train"]))
    ev = [r for r in read_jsonl(cdir("D09") / "scenarios.jsonl") if r["provenance"]["split"] != "train"]; ref = {r["scenario_id"]: r["labels"] for r in read_jsonl(cdir("D09") / "reference_actions.jsonl")}
    for sp in ("dev", "test"):
        base = OUT / "multi_agent_evaluation"; L = [r for r in ev if r["provenance"]["split"] == sp]
        write_jsonl(base / f"scenarios.{sp}.jsonl", L); write_jsonl(base / f"answer_key.{sp}.jsonl", [dict(scenario_id=r["scenario_id"], labels=ref[r["scenario_id"]]) for r in L])
        mp = [r for r in read_jsonl(cdir("D06") / "multiparty_instances.jsonl") if r["provenance"]["split"] == sp]; write_jsonl(base / f"multiparty.{sp}.jsonl", mp); STATS.setdefault("multi_agent_evaluation", {})[sp] = dict(scenarios=len(L), multiparty=len(mp))
    write_json(OUT / "export_statistics.json", STATS); print(json.dumps(STATS, indent=1))


if __name__ == "__main__":
    main()

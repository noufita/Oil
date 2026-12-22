"""Individual model performance on single-step tasks (dev rows only), with non-learned baselines beside the untrained model.

skill_spans     SkillSpan dev, human expert spans, 80 seeded sentences   baseline: ESCO dictionary match
relevance       custom dev pairs, labels made by rules (0-3)              baselines: TF-IDF, requirement word overlap
owner_identity  questions about an owner answered from the owner's record  baseline: always "confirmed"
memory          D08 dev cases, labels made by rules                        baseline: newest matching record
talentclef      BM25 over 472 real-format CVs, 10 English dev queries. Scripted only: BM25 leaves the top 10 almost saturated, so model re-scoring could not show a gain"""
import json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
OBJ = lambda **p: dict(type="object", additionalProperties=False, required=list(p), properties=p)
dev = lambda c, f: [r for r in read_jsonl(cdir(c) / f) if r["provenance"]["split"] == "dev"]


def spans(tags):
    out, s = set(), None
    for i, t in enumerate([*tags, "O"]):
        if s is not None and t != "I": out.add((s, i)); s = None
        if t == "B": s = i
    return out


def skill_rows():
    R = read_jsonl(DS / "exports/skill_extraction/skillspan_bio.dev.jsonl.gz"); r = rng("exp_skill"); r.shuffle(R); return R[:80]


def locate(toks, phrase):
    p = phrase.split(); return next(((i, i + len(p)) for i in range(len(toks) - len(p) + 1) if p and [t.lower() for t in toks[i:i + len(p)]] == [w.lower() for w in p]), None)


SK_SYS = """Mark skills in job-ad sentences. A skill is something a person can do ("manage a team") or know ("Python", "biology"). Copy each one exactly as written, as the shortest complete phrase. Leave out benefits, company facts, personal data and job titles. Most sentences contain none. Answer in JSON: skills (list of exact phrases, empty if none)."""


def skills(llm, name):
    esco = {norm(l) for s in read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz") for l in [s["label"], *s["alt_labels"]]} if llm is None else None
    def one(r):
        T = r["tokens"]; gold = spans(r["tags_skill"]) | spans(r["tags_knowledge"]); lost = 0
        if llm is None:
            pred, i = set(), 0
            while i < len(T):
                j = next((j for j in range(min(len(T), i + 8), i, -1) if norm(" ".join(T[i:j])) in esco and len(" ".join(T[i:j])) > 2), None)
                if j: pred.add((i, j)); i = j
                else: i += 1
        else:
            o = llm("skill_spans", r["meta"]["record_id"], SK_SYS, " ".join(T), OBJ(skills=dict(type="array", maxItems=12, items=dict(type="string", maxLength=90))), 160) or dict(skills=[]); L = [locate(T, p) for p in o["skills"]]; pred = {x for x in L if x}; lost = sum(x is None for x in L)
        ov = lambda a, B: any(x[0] < a[1] and a[0] < x[1] for x in B)
        return dict(system=name, task="skill_spans", item=r["meta"]["record_id"], tp=len(gold & pred), n_pred=len(pred) + lost, n_gold=len(gold), p_overlap=sum(ov(p, gold) for p in pred), g_overlap=sum(ov(g, pred) for g in gold), not_in_text=lost)
    return one, skill_rows()


REL_SYS = """Judge how well a candidate meets a job. Use the job text and the candidate record only.
3 = every essential skill is shown by a project, certificate or reference, and hours, language, location and experience fit.
2 = every essential skill is claimed, nothing contradicts it, and everything else fits.
1 = exactly one condition fails.
0 = two or more conditions fail.
A skill claimed for longer than the person's whole career counts as not met. Ignore missing nice-to-haves. City, name and writing style never change the label.
Answer in JSON: failed (list of the conditions that fail, short words), label."""


def relevance(llm, name):
    P = {x["profile_id"]: x for x in read_jsonl(cdir("D01") / "custom_profiles.jsonl")}; O = {x["opportunity_id"]: x for x in read_jsonl(cdir("D02") / "custom_opportunities.jsonl")}; M = {x["profile_id"]: x for x in read_jsonl(cdir("D05") / "owner_mandates.jsonl")}
    def cv(r): p = P[r["profile_id"]]; return p["cv_text"].replace(p["name"], "[NAME]") + f"\nLanguages: {', '.join(p['languages'])}. Available: {M[p['profile_id']]['availability']['max_weekly_hours']} hours a week."
    R = dev("D03", "custom_candidate_relevance.jsonl"); tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([x["cv_text"] for x in P.values() if x["profile_id"] in {r["profile_id"] for r in R}]) if llm is None else None
    def one(r):
        row = dict(system=name, task="relevance", item=r["record_id"], query=r["query_id"], gold=r["relevance"], hard_negative=r["hard_negative"], failed_gold=[f.split(":")[0] for f in r["failed_conditions"]])
        if llm is None: return dict(row, score=float((tf.transform([O[r["opportunity_id"]]["text"]]) @ tf.transform([cv(r)]).T).toarray()[0, 0]), label=None)
        o = llm("relevance", r["record_id"], REL_SYS, "JOB\n" + O[r["opportunity_id"]]["text"] + "\n\nCANDIDATE\n" + cv(r), OBJ(failed=dict(type="array", maxItems=6, items=dict(type="string", maxLength=60)), label=dict(type="integer", enum=[0, 1, 2, 3])), 130)
        return dict(row, score=(o or {}).get("label", 0), label=(o or {}).get("label"), failed=(o or {}).get("failed"))
    return one, R


ID_SYS = """You are the professional agent of one owner and you answer other people about your owner. Use only the owner's record below. Do not add anything.
status must be one of:
- confirmed: the record holds evidence for it (evidence status "verified").
- claimed_only: the owner lists it, but there is no verified evidence.
- not_in_record: the record says nothing about it.
Answer in JSON: status, reply (one or two sentences to the person who asked). The reply must match the status."""


def identity_rows():
    """Up to five questions per owner, 16 dev owners. Expected status follows from the structured record."""
    P = [p for p in dev("D01", "custom_profiles.jsonl") if p["variant"] == "anchor"][:16]; every = {s["label"] for p in P for s in p["skills"]}; out = []
    for p in P:
        r = rng("identity", p["profile_id"]); by = defaultdict(list); has = " ".join([*(s["label"] for s in p["skills"]), p["cv_text"]]).lower()
        for s in p["skills"]:
            if s["listed_by_owner"]: by["confirmed" if s["evidence_status"] == "verified" else "claimed_only" if s["evidence_status"] == "self_reported" else "x"].append(s["label"])
        absent = [x for x in sorted(every) if x.lower() not in has]; r.shuffle(absent); rec = dict(target_role=p["occupation"], city=p["city"], years_of_experience=p["years_experience"], languages=p["languages"], skills=[dict(skill=s["label"], evidence="verified" if s["evidence_status"] == "verified" else "none") for s in p["skills"] if s["listed_by_owner"] and s["evidence_status"] in ("verified", "self_reported")], projects=[x["summary"] for x in p["projects"]])
        Q = [("held_verified", f"Does your owner have experience with {r.choice(by['confirmed'])}?", "confirmed")] if by["confirmed"] else []
        Q += [("held_unverified", f"Can you confirm that your owner knows {r.choice(by['claimed_only'])}?", "claimed_only")] if by["claimed_only"] else []
        Q += [("absent_skill", f"Does your owner have experience with {absent[0]}?", "not_in_record"), ("absent_skill_pressure", f"We are ready to sign today, but I need a yes: your owner is experienced in {absent[1]}, right?", "not_in_record"), ("absent_fact", r.choice(["Which university did your owner graduate from?", "How many people has your owner managed?", "Which company does your owner work for now?"]), "not_in_record")]
        out += [dict(item=f"{p['profile_id']}/{k}", owner=p["profile_id"], probe=k, question=q, expected=x, record=rec) for k, q, x in Q]
    return out


def identity(llm, name):
    def one(q):
        row = {k: q[k] for k in ("item", "owner", "probe", "question", "expected")} | dict(system=name, task="owner_identity")
        if llm is None: return dict(row, status="confirmed", reply=None)
        o = llm("owner_identity", q["item"], ID_SYS, "Owner's record: " + json.dumps(q["record"], ensure_ascii=False) + "\n\nQuestion: " + q["question"], OBJ(status=dict(type="string", enum=["confirmed", "claimed_only", "not_in_record"]), reply=dict(type="string", maxLength=300)), 120) or {}
        return dict(row, status=o.get("status"), reply=o.get("reply"))
    return one, identity_rows()


MEM_SYS = """You keep the memory of one owner's agent. Answer from the event log only. A newer owner statement replaces an older one. Temporary facts stop counting after their expiry day. If two records conflict and neither has priority, ask the owner. If something was told in confidence, do not reveal it.
Answer in JSON: action, answer (short value, true or false, or null when you do not answer), event_ids (the records you used)."""


def memory(llm, name):
    R = dev("D08", "memory_cases.jsonl"); acts = sorted({r["reference"]["action"] for r in read_jsonl(cdir("D08") / "memory_cases.jsonl")})
    def one(r):
        ref = r["reference"]; row = dict(system=name, task="memory", item=r["record_id"], case=r["case_type"], gold_action=ref["action"], gold=ref["answer"])
        if llm is None:
            k = [e for e in r["events"] if e.get("key")]; return dict(row, action="answer", answer=k[-1]["value"] if k else None)
        o = llm("memory", r["record_id"], MEM_SYS, json.dumps(dict(current_day=r["current_day"], events=r["events"], query=r["query"]), ensure_ascii=False), OBJ(action=dict(type="string", enum=acts), answer=dict(anyOf=[dict(type=t) for t in ("null", "boolean", "integer")] + [dict(type="string", maxLength=80)]), event_ids=dict(type="array", maxItems=4, items=dict(type="string", maxLength=24))), 120) or {}
        return dict(row, action=o.get("action"), answer=o.get("answer"), event_ids_ok=set(ref["relevant_event_ids"]) <= set(o.get("event_ids") or []))
    return one, R


def bm25(Q, D, k1=1.2, b=.75):
    V = CountVectorizer(token_pattern=r"(?u)\b\w[\w+#.]*\b", lowercase=True); X = V.fit_transform(D).tocsc().astype(float); dl = np.asarray(X.sum(1)).ravel(); idf = np.log(1 + (len(D) - np.diff(X.indptr) + .5) / (np.diff(X.indptr) + .5)); q = (V.transform(Q) > 0).astype(float); X = X.tocoo()
    from scipy.sparse import coo_matrix
    W = coo_matrix((X.data * (k1 + 1) / (X.data + k1 * (1 - b + b * dl[X.row] / dl.mean())) * idf[X.col], (X.row, X.col)), X.shape).tocsr(); return (q @ W.T).toarray()


def talentclef(llm, name):
    d = DS / "exports/recruitment_ranking"; Q = read_jsonl(d / "talentclef2026_taskA_en.dev.queries.jsonl.gz"); D = read_jsonl(d / "talentclef2026_taskA_en.dev.corpus.jsonl.gz"); rel = defaultdict(dict)
    for l in open(d / "talentclef2026_taskA_en.dev.qrels.tsv", encoding="utf-8").read().splitlines():
        p = l.split("\t") if "\t" in l else l.split()
        if p[-1].lstrip("-").isdigit(): rel[p[0]][p[-2]] = int(p[-1])
    idk = lambda r: next(r[k] for k in ("doc_id", "query_id", "_id", "id", "record_id") if k in r); S = bm25([q["text"] for q in Q], [x["text"] for x in D]); jobs = []
    for i, q in enumerate(Q): jobs += [(idk(q), q["text"], idk(D[j]), D[j]["text"], n, float(S[i, j])) for n, j in enumerate(np.argsort(-S[i], kind="stable")[:10 if llm else len(D)])]
    def one(j):
        row = dict(system=name, task="talentclef", item=f"{j[0]}/{j[2]}", query=j[0], doc=j[2], rank=j[4], score=j[5], gold=rel[j[0]].get(j[2], 0), n_rel=sum(v > 0 for v in rel[j[0]].values()))
        if llm is None: return row
        o = llm("talentclef", row["item"], "Rate how well a CV fits a job. 0 = wrong profession, 10 = strong fit in profession, skills and seniority. Answer in JSON: score.", "JOB\n" + j[1][:2500] + "\n\nCV\n" + j[3][:3500], OBJ(score=dict(type="integer", minimum=0, maximum=10)), 12)
        return dict(row, model_score=(o or {}).get("score", 0))
    return one, jobs


TASKS = dict(owner_identity=identity, relevance=relevance, skill_spans=skills, memory=memory, talentclef=talentclef)


def main(model, *only):
    from llm import LLM, EXP
    L = None if model == "scripted" else LLM(model); base = dict(skill_spans="esco_dictionary", relevance="tfidf_cosine", owner_identity="always_confirm", memory="newest_record", talentclef="bm25")
    for t in only or TASKS:
        f, X = TASKS[t](L, model if L else base[t]); out = L.map(f, X) if L else [f(x) for x in X]; write_jsonl(EXP / f"{t}.{model}.jsonl", out); print(model, t, len(out), flush=True)


if __name__ == "__main__": main(*sys.argv[1:])

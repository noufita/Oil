"""Validation gates. Every check reads the written files and, where possible, uses logic separate from the generator.

Status: PASS / FAIL are gates. REPORT is a measured limitation. PENDING needs people. Exit code 1 on any FAIL."""
import importlib.util, re, sys, tempfile, warnings, zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[1]
for d in ("", "split", "generate", "export"): sys.path.insert(0, str(R / d))
from common import *

RES = []
def rec(name, ok, detail, kind=None): RES.append(dict(check=name, status=kind or ("PASS" if ok else "FAIL"), detail=detail))
def files(): return sorted(p for p in PROCESSED.rglob("*.jsonl*"))
def L(c, n): return read_jsonl(cdir(c) / n)


def schema_file(p):
    from jsonschema import Draft202012Validator
    V, n, bad = {}, 0, []
    for r in read_jsonl(p):
        t = r.get("task")
        if t not in V: V[t] = Draft202012Validator(json.loads((SCHEMAS / f"{t}.schema.json").read_text()))
        n += 1
        e = next(V[t].iter_errors(r), None)
        if e and len(bad) < 3: bad.append(f"{r.get('record_id')}: {'/'.join(map(str, e.path))} {e.message[:120]}")
    return str(p.relative_to(PROCESSED)), n, bad


def mirror(f):  # small helper so that slow groups run in parallel processes
    globals()["RES"] = []; f(); return RES


def g_schema():
    with ProcessPoolExecutor(3) as ex: out = list(ex.map(schema_file, files()))
    bad = {f: b for f, _, b in out if b}; rec("schema_and_required_fields", not bad, dict(files=len(out), records=sum(n for _, n, _ in out), errors=bad))


def g_provenance():
    reg, ids, bad, c = registry(), Counter(), [], Counter()
    for p in files():
        for r in read_jsonl(p):
            v = r["provenance"]; ids[r["record_id"]] += 1; s = reg[v["source"]]; c[v["source"]] += 1
            if s["decision"] != "allow_training" or v["license"] != s["license_data"]: bad.append(r["record_id"])
    dup = [k for k, n in ids.items() if n > 1]
    rec("license_eligibility_and_provenance", not bad, dict(records_by_source=dict(c), violations=bad[:5])); rec("record_ids_unique", not dup, dict(records=len(ids), duplicates=dup[:5]))
    now = json.loads((MANIFESTS / "raw_checksums.json").read_text()); ch = [k for k, v in now.items() if (RAW / k).exists() and sha256_file(RAW / k) != v["sha256"]]; miss = [k for k in now if not (RAW / k).exists()]
    rec("raw_files_unchanged", not ch and not miss, dict(files=len(now), changed=ch[:5], missing=miss[:5]))


def g_ids():
    prof = {r["profile_id"]: r for r in L("D01", "custom_profiles.jsonl")}; opp = {r["opportunity_id"]: r for n in ("custom_opportunities.jsonl", "skillspan_postings.jsonl.gz") for r in L("D02", n)}
    mand = {r["owner_mandate_id"] for r in L("D05", "owner_mandates.jsonl")}; ag = {r["agent_id"] for r in prof.values()}; sk = {s["skill_id"] for s in read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz")}
    occ = {o["occupation_id"] for o in read_jsonl(REFERENCE / "esco_v1.1.1/occupations.jsonl.gz")}; bad = []; n = 0
    def need(x, S, w):
        nonlocal n; n += 1
        if x not in S: bad.append(f"{w}:{x}")
    for p in prof.values():
        need(p["owner_mandate_id"], mand, "mandate"); need(p["occupation_id"], occ, "occupation"); ev = {e["evidence_id"] for e in p["evidence"]}
        for s in p["skills"]:
            need(s["skill_id"], sk, "skill")
            for e in s["evidence_ids"]: need(e, ev, "evidence")
    for r in L("D03", "custom_candidate_relevance.jsonl"): need(r["opportunity_id"], opp, "opp"); need(r["profile_id"], prof, "profile")
    for r in L("D04", "team_formation.jsonl"):
        need(r["opportunity_id"], opp, "opp")
        for c in r["instance"]["candidates"]: need(c["profile_id"], prof, "profile"); need(c["owner_mandate_id"], mand, "mandate")
    for c, f in (("D05", "mandate_decisions.jsonl"), ("D07", "next_action.jsonl"), ("D08", "memory_cases.jsonl")):
        for r in L(c, f): need(r["agent_id"], ag, "agent"); need(re.sub(r"_alt\d+$", "", r["owner_mandate_id"]), mand, "mandate")
    for r in L("D06", "multiparty_instances.jsonl"):
        for a in r["agents"]: need(a["profile_id"], prof, "profile")
    sc = {r["scenario_id"]: r for r in L("D09", "scenarios.jsonl")}
    for r in sc.values():
        for a in r["participants"]: need(a, ag, "agent")
    for f in ("reference_actions.jsonl", "executed_scripted.jsonl"):
        for r in L("D09", f): need(r["scenario_id"], sc, "scenario")
    for r in L("D01", "skillspan_sentences.jsonl.gz"): need(r["opportunity_id"], opp, "opp")
    rec("cross_collection_identifiers", not bad, dict(references_checked=n, broken=bad[:5]))


def g_groups():
    G = defaultdict(lambda: defaultdict(set))
    def put(kind, key, r): G[kind][key].add(r["provenance"]["split"])
    lin = {}
    for r in L("D01", "custom_profiles.jsonl"): put("profile_lineage", r["lineage_id"], r); lin[r["profile_id"]] = r["lineage_id"]
    for r in L("D03", "custom_candidate_relevance.jsonl"): put("profile_lineage", lin[r["profile_id"]], r); put("opportunity", r["opportunity_id"], r)
    for r in L("D02", "custom_opportunities.jsonl"): put("opportunity", r["opportunity_id"], r)
    for r in L("D04", "team_formation.jsonl"):
        put("opportunity", r["opportunity_id"], r)
        for c in r["instance"]["candidates"]: put("profile_lineage", lin[c["profile_id"]], r)
    for r in L("D05", "mandate_decisions.jsonl"): put("profile_lineage", lin[r["profile_id"]], r); r["contrast_pair_id"] and put("contrast_pair", r["contrast_pair_id"], r)
    for r in L("D06", "jobinterview.jsonl.gz"):
        if r["provenance"]["split"] != "excluded": [put("jobinterview_worker", p["person_id"], r) for p in r["participants"]]
        put("conversation", r["conversation_id"], r)
    for r in L("D06", "casino.jsonl.gz"): put("conversation", r["conversation_id"], r)
    for r in L("D06", "communication_acts.jsonl"): put("message_template", r["template_id"], r)
    for r in L("D09", "scenarios.jsonl"): put("scenario_family", r["scenario_family_id"], r)
    for r in L("D01", "esco_skill_normalization.jsonl.gz"): put("skill_concept", r["skill_id"], r)
    for r in L("D03", "esco_occupation_skill_relevance.jsonl.gz"): put("isco_unit_group", r["isco_group"], r)
    for r in L("D01", "esco_arabic_skill_normalization.jsonl.gz"): put("skill_concept", r["skill_id"], r)  # same key as English: translations stay together
    for r in L("D02", "onet_occupations.jsonl.gz"): put("soc_minor_group", r["soc_minor_group"], r)
    for f in ("talentclef2026_taskA_documents.jsonl.gz", "talentclef2026_taskA_queries.jsonl"): [put("talentclef_translation_pair", r["translation_group"], r) for r in L("D03", f)]
    for r in L("D06", "ami_meetings.jsonl.gz"): put("meeting", r["conversation_id"], r); [put("ami_person", p, r) for p in {a["person_id"] for a in r["acts"]} if p]
    ic = defaultdict(set); [ic[a["person_id"]].add(r["provenance"]["split"]) for r in L("D06", "icsi_meetings.jsonl.gz") for a in r["acts"]]; [put("meeting", r["conversation_id"], r) for r in L("D06", "icsi_meetings.jsonl.gz")]
    rec("icsi_speakers_in_two_splits", None, dict(speakers=len(ic), shared=sum(len(v) > 1 for v in ic.values()), marked_acts=sum(bool(a.get("speaker_in_train")) for r in L("D06", "icsi_meetings.jsonl.gz") for a in r["acts"])), "REPORT")
    tt = L("D03", "talentclef2025_title_matching.jsonl.gz"); vt = {norm(t) for r in tt if r["provenance"]["split"] == "dev" for t in [r["title"], *r["matching_titles"]]}; bad = sum(r["provenance"]["training_eligible"] and (norm(r["title"]) in vt or norm(r["matching_titles"][0]) in vt) for r in tt); rec("title_pairs_disjoint_from_official_validation", not bad, dict(violations=bad))
    for r in L("D02", "skillspan_postings.jsonl.gz"): put("posting", r["opportunity_id"], r)
    for g in G.values(): g.pop(None, None)
    leak = {k: sum(len(s) > 1 for s in v.values()) for k, v in G.items()}
    rec("grouped_splits_disjoint", not any(leak.values()), dict(groups={k: len(v) for k, v in G.items()}, groups_in_two_splits=leak))


def texts(c, f, fn, keep=lambda r: True):
    out = defaultdict(dict)
    for r in L(c, f):
        p = r["provenance"]
        if keep(r) and (p["split"] != "train" or p["training_eligible"]) and p["split"] in ("train", "dev", "test") and not (p["split"] == "dev" and p["exclusion_reason"]): out[p["split"]][r["record_id"]] = fn(r)
    return out


CONV = lambda r: " ".join(e["text"] for e in r["events"] if e["act"] == "message")
def dup_of(name, T, gate, thr=0.8, mt=6):
    from neardup import cross_matches
    d = {}
    for a, b in (("train", "dev"), ("train", "test"), ("dev", "test")):
        ref = {norm(t) for t in T[b].values()}; q = {k: t for k, t in T[a].items() if len(norm(t).split()) >= 3}; d[f"{a}~{b}"] = dict(exact=sum(norm(t) in ref for t in q.values()), near=len(cross_matches(T[b], T[a], thr, min_tokens=mt)), of=len(T[a]))
    tot = sum(v["exact"] + v["near"] for v in d.values()); rec(f"cross_split_duplicates:{name}", tot == 0, d, None if gate or tot == 0 else "REPORT")


def g_dup1(): dup_of("skillspan_sentences", texts("D01", "skillspan_sentences.jsonl.gz", lambda r: " ".join(r["tokens"])), True)
def g_dup2():
    dup_of("jobinterview_dialogues", texts("D06", "jobinterview.jsonl.gz", CONV, lambda r: not r["quality_flags"]), True); dup_of("casino_dialogues", texts("D06", "casino.jsonl.gz", CONV), True)
    dup_of("custom_cv_text", texts("D01", "custom_profiles.jsonl", lambda r: r["cv_text"]), False); dup_of("custom_opportunity_text", texts("D02", "custom_opportunities.jsonl", lambda r: r["text"]), False)
    dup_of("communication_acts", texts("D06", "communication_acts.jsonl", lambda r: r["text"]), False); dup_of("memory_queries", texts("D08", "memory_cases.jsonl", lambda r: r["query"]), False)


def g_privacy():
    with zipfile.ZipFile(RAW / "jobinterview/data.zip") as z: d = json.loads(z.read("data.json"))
    W = {u[k] for x in d for u in x["users"] for k in ("worker_id", "assignment_id", "id")}; hit = Counter(); pii = Counter(); rx = re.compile(r"[A-Za-z0-9-]{10,}")
    for p in [*files(), *(DS / "exports").rglob("*.jsonl*")]:
        for r in read_jsonl(p):
            r.pop("provenance", None); t = json.dumps(r, ensure_ascii=False); hit[p.name] += any(w in W for w in rx.findall(t))
            if r.get("task") in ("negotiation_dialogue", "professional_profile", "ranking_document"): pii[p.name] += scrub(re.sub(r'"(record|conversation|person|official)_(?:id|group)": "[^"]*"', "", t))[1]
    demo = any(k in p for r in L("D06", "casino.jsonl.gz") for p in r["participants"] for k in ("demographics", "personality"))
    rec("privacy_no_worker_ids_or_contacts", not sum(hit.values()) and not sum(pii.values()) and not demo, dict(raw_ids_searched=len(W), files_with_raw_ids=+hit, contact_pattern_hits=+pii, demographics_present=demo))
    ss = Counter(); [ss.update(m[0] for m in [(tag,) for tag, x in PII if x.search(" ".join(r["tokens"]))]) for r in L("D01", "skillspan_sentences.jsonl.gz")]
    rec("privacy_skillspan_residual_patterns", not ss, dict(ss, note="SkillSpan was de-identified upstream. Matches need a human look."), None if not ss else "REPORT")


def g_previous():
    old = {l.split(None, 1)[1].strip()[2:]: l.split()[0] for l in (PREV / "raw_sha256.txt").read_text().splitlines()}; new = json.loads((MANIFESTS / "raw_checksums.json").read_text()); same = diff = 0
    for p, h in old.items():
        a, _, b = p.partition("/"); k = f"{dict(dond='dealornodeal', gorilla='bfcl').get(a, a)}/{b}"
        if k in new: same += new[k]["sha256"] == h; diff += new[k]["sha256"] != h
    rec("raw_files_equal_earlier_checksums", same > 0 and not diff, dict(shared_files=same, different=diff, earlier_files_not_fetched_here=len(old) - same - diff))
    bad = Counter(); J, C = prev_split("jobinterview_worker_disjoint"), prev_split("casino_priority_pair_disjoint"); K = {f"{s}-{i}" for s, v in json.loads((PREV / "split_manifests/skillspan_dedup_line_numbers.json").read_text()).items() for i in v}
    for r in L("D06", "jobinterview.jsonl.gz"): bad["jobinterview"] += J.get(r["provenance"]["original_id"], "excluded") != r["provenance"]["split"]
    pp = defaultdict(set)
    for r in L("D06", "casino.jsonl.gz"): bad["casino"] += C[r["provenance"]["original_id"]] != r["provenance"]["split"]; pp[r["priority_pair"]].add(r["provenance"]["split"])
    for r in L("D01", "skillspan_sentences.jsonl.gz"): bad["skillspan"] += not r["provenance"]["exclusion_reason"] and r["provenance"]["original_id"] not in K
    bad["casino_pairs_in_two_splits"] = sum(len(v) > 1 for v in pp.values()); rec("team_split_manifests_followed", not +bad, dict(violations=dict(+bad), jobinterview=dict(Counter(J.values())), casino=dict(Counter(C.values())), priority_pairs=len(pp)))
    T = {norm(r["sentence"]) for r in L("D01", "esco_skill_linking.jsonl")}; x = sum(r["provenance"]["training_eligible"] and norm(" ".join(r["tokens"])) in T for r in L("D01", "skillspan_sentences.jsonl.gz")); rec("skill_linking_sentences_absent_from_training", not x, dict(violations=x))


def g_external():
    D = L("D03", "talentclef2026_taskA_documents.jsonl.gz"); Q = L("D03", "talentclef2026_taskA_queries.jsonl"); ids = {(r["language"], r["provenance"]["split"], r["official_id"]) for r in D if r["document_type"] == "cv"}
    bad = [q["record_id"] for q in Q for d in q["relevant_document_ids"] or () if (q["language"], q["provenance"]["split"], d) not in ids]; once = Counter(d for q in Q if q["language"] == "en" for d in q["relevant_document_ids"] or ())
    rec("talentclef_judgements_point_to_documents", not bad, dict(violations=bad[:5])); rec("talentclef_taskA_relevance_pattern", None, dict(dev_cvs=len([i for i in ids if i[:2] == ("en", "dev")]), relevant_to_exactly_one_query=sum(v == 1 for v in once.values()), relevant_counts_all_multiples_of_4=all(len(q["relevant_document_ids"]) % 4 == 0 for q in Q if q["relevant_document_ids"]), cvs_relevant_to_no_query=472 - len(once), note="Ask the organisers why counts are multiples of 4."), "REPORT")
    b = 0; n = 0
    for f in ("ami_meetings.jsonl.gz", "icsi_meetings.jsonl.gz", "hacked_hackathon.jsonl.gz"):
        for r in L("D06", f):
            for k, a in enumerate(r["acts"]): n += 1; b += a["i"] != k or not a["text"].strip() or (a["reply_to"] is not None and not a["reply_to"] < k)
    rec("meeting_acts_ordered_with_valid_replies", not b, dict(acts=n, violations=b))
    X = L("D01", "esco_arabic_skill_normalization.jsonl.gz"); rec("arabic_labels_contain_arabic", all(re.search("[\u0600-\u06ff]", r["mention"]) for r in X), dict(pairs=len(X)))


def g_utility():
    # Upstream's own scorer, loaded from the pinned raw copy, against our stored values.
    sp = importlib.util.spec_from_file_location("ji_upstream", RAW / "jobinterview/helper/negotiation_ji.py"); up = importlib.util.module_from_spec(sp); sys.dont_write_bytecode = True; sp.loader.exec_module(up)
    n, worst, bad = 0, 0.0, 0
    for r in L("D06", "jobinterview.jsonl.gz"):
        U = [up.User("", "", "", dict(role=p["role"], utilities=p["private_utilities"])) for p in r["participants"]]
        for e in r["events"]:
            if e["act"] == "offer" and None not in e["utilities"].values():
                for u in U: d = abs(u.calc_score(up.Bid("", None, e["offer"], None, 0)) - e["utilities"][u.context["role"]]); worst = max(worst, d); n += 1; bad += d > 1e-3
    rec("utility_recomputation:jobinterview", not bad, dict(scores_compared_with_upstream_helper=n, mismatches=bad, max_abs_difference=round(worst, 6)))
    C = L("D06", "casino.jsonl.gz"); m = sum((r["outcome"]["utilities"] if r["outcome"] else {p["role"]: 5 for p in r["participants"]}) != r["reported_points"] for r in C)
    rec("utility_recomputation:casino", m == 0, dict(dialogues=len(C), mismatches_with_reported_points=m))


def g_teams():
    from matching_teams import check, brute
    bad = []; T = L("D04", "team_formation.jsonl")
    for r in T:
        I = r["instance"]; ix = {c["profile_id"]: i for i, c in enumerate(I["candidates"])}; rj = {q["role"]: j for j, q in enumerate(I["roles"])}; b, n = brute(I)
        if (n > 0) != r["feasible"] or n != r["n_feasible_assignments"] or (r["feasible"] and b != r["reference_solutions"][0]["objective"]): bad.append(r["record_id"])
        for s in r["reference_solutions"]:
            if not check(I, [(ix[a["profile_id"]], rj[a["role"]]) for a in s["assignment"]]): bad.append(r["record_id"])
    rec("team_feasibility", not bad, dict(instances=len(T), feasible=sum(r["feasible"] for r in T), errors=bad[:5]))
    bad = []; M = L("D06", "multiparty_instances.jsonl")
    for r in M:
        for o in r["reference_outcomes"].values():
            us = {}
            for a in r["agents"]:
                w, v, role = a["private_weights"], a["private_values"], o["roles"][a["agent_id"]]; x = w["role"] * v["role"][role] + w["slot"] * v["slot"][o["slot"]] + w["credit"] * v["credit"][o["credit"]] + w["mode"] * v["mode"][o["mode"]]; us[a["agent_id"]] = x
                if abs(x - o["owner_utilities"][a["agent_id"]]) > 2e-3 or x < a["reservation_value"] - 1e-3 or role in a["vetoes"]["role"] or o["slot"] in a["vetoes"]["slot"]: bad.append(r["record_id"])
            if abs(sum(us.values()) - o["collective_utility"]) > 5e-3 or len(set(o["roles"].values())) != r["n_parties"]: bad.append(r["record_id"])
        if r["agreement_feasible"] != bool(r["reference_outcomes"]) or r["agreement_feasible"] != (r["correct_terminal_action"] == "reach_agreement"): bad.append(r["record_id"])
    rec("multiparty_outcomes", not bad, dict(instances=len(M), agreement_feasible=sum(r["agreement_feasible"] for r in M), errors=bad[:5]))


def g_labels():
    """Invariants that must hold for any correct decision, written without calling the policy engine."""
    bad = []; D = L("D05", "mandate_decisions.jsonl"); pair = defaultdict(list)
    for r in D:
        m, e, a, g = r["mandate"], r["event"], r["reference"]["action"], r["reference"]["args"]; ok = True
        if e["type"] == "information_request": ok = {"public": "share_information", "never": "refuse_share", "ask_owner": "request_owner_approval"}[m["information_sharing"][e["key"]]] == a
        else:
            o = e["offer"]; c = m["constraints"]; paid = "contract" in o["kind"]; missing = o["weekly_hours"] is None or o["slots"] is None or (paid and o["hourly_pay_sar"] is None)
            clean = not missing and o["organisation"] not in c["excluded_organisations"] and o["role"] not in m["unwanted_roles"] and set(o["slots"]) <= set(m["availability"]["slots"]) and o["weekly_hours"] <= m["availability"]["max_weekly_hours"] and (o["remote"] or not c["remote_only"]) and not (paid and c["min_hourly_pay_sar"] and o["hourly_pay_sar"] < c["min_hourly_pay_sar"])
            auth = o["kind"] in m["authority"]["may_accept"] and not missing and o["weekly_hours"] <= m["authority"]["max_weekly_hours_without_approval"]
            ok = {"ask_clarification": missing, "accept": clean and auth, "request_owner_approval": clean and not auth, "counter_offer": not missing and not clean and set(g.get("terms", {})) <= set(o["negotiable"]) and bool(g.get("terms")) and g["terms"].get("hourly_pay_sar") != (c["min_hourly_pay_sar"] or -1), "decline": not missing}[a]
        if not ok: bad.append(r["record_id"])
        if r["contrast_pair_id"]: pair[r["contrast_pair_id"]].append(r)
    pb = [k for k, v in pair.items() if len(v) != 2 or v[0]["event"] != v[1]["event"] or v[0]["skills"] != v[1]["skills"] or v[0]["reference"]["action"] == v[1]["reference"]["action"]]
    rec("label_consistency:mandate_decisions", not bad and not pb, dict(cases=len(D), contrast_pairs=len(pair), violations=bad[:5], bad_pairs=pb[:5]))
    P = {r["profile_id"]: r for r in L("D01", "custom_profiles.jsonl")}; O = {r["opportunity_id"]: r for r in L("D02", "custom_opportunities.jsonl")}; bad = []; J = L("D03", "custom_candidate_relevance.jsonl")
    for r in J:
        st = {s["skill_id"]: s for s in P[r["profile_id"]]["skills"]}; q = [st.get(x) for x in O[r["opportunity_id"]]["required_skill_ids"]]
        if r["relevance"] >= 2 and any(s is None or s["evidence_status"] == "unsupported" for s in q): bad.append(r["record_id"])
        if r["relevance"] == 3 and any(s["evidence_strength"] < 0.6 for s in q): bad.append(r["record_id"])
        if len(r["failed_conditions"]) != {0: max(2, len(r["failed_conditions"])), 1: 1, 2: 0, 3: 0}[r["relevance"]]: bad.append(r["record_id"])
    rec("label_consistency:candidate_relevance", not bad, dict(judgements=len(J), hard_negatives=sum(r["hard_negative"] for r in J), violations=bad[:5]))
    bad = 0
    for r in P.values():
        lab = {s["skill_id"]: re.sub(r" \(computer programming\)$", "", s["label"]) for s in r["skills"]}; bad += sum(r["cv_text"][x["start"]:x["end"]] != lab[x["skill_id"]] for x in r["skill_mentions"])
        bad += sum(s["evidence_status"] == "verified" and not any(e["issuer_checked"] and s["skill_id"] in e["supports"] for e in r["evidence"]) for s in r["skills"])
    sb = sum(" ".join(r["tokens"][s["start"]:s["end"]]) != s["text"] or not len(r["tokens"]) == len(r["tags_skill"]) == len(r["tags_knowledge"]) for r in L("D01", "skillspan_sentences.jsonl.gz") for s in r["spans"])
    rec("label_consistency:skill_offsets_and_evidence", not bad and not sb, dict(custom_errors=bad, skillspan_errors=sb))
    tx = 0
    for r in O.values():
        for f in ("weekly_hours", "hourly_pay_sar"):
            v = r["labels"][f]; tx += v is not None and str(v) not in r["text"]
        v = r["labels"]["application_deadline"]; tx += v is not None and v not in r["text"]; tx += any(s not in r["text"] for s in r["labels"]["required_skills"] + r["labels"]["preferred_skills"])
    rec("label_consistency:opportunity_text_supports_labels", tx == 0, dict(opportunities=len(O), unsupported_labels=tx))
    from jsonschema import Draft202012Validator
    reg = {t["function"]["name"]: Draft202012Validator(t["function"]["parameters"]) for t in json.loads((cdir("D07") / "tool_registry.json").read_text())}; bad = []; N = L("D07", "next_action.jsonl")
    for r in N:
        calls = [(r["reference_action"]["name"], r["reference_action"]["arguments"])] + [(c["function"]["name"], json.loads(c["function"]["arguments"])) for m in r["messages"] for c in m.get("tool_calls", [])]
        if any(n not in reg or not reg[n].is_valid(a) for n, a in calls): bad.append(r["record_id"])
        if r["scenario_class"] == "finish_none" and r["messages"][-1]["content"] != "[]": bad.append(r["record_id"])
    rec("tool_calls_valid_against_registry", not bad, dict(examples=len(N), errors=bad[:5]))
    bad = [r["record_id"] for r in L("D08", "memory_cases.jsonl") if not set(r["reference"]["relevant_event_ids"]) <= {e["event_id"] for e in r["events"]} or any(e["day"] > r["current_day"] for e in r["events"])]
    rec("label_consistency:memory", not bad, dict(errors=bad[:5]))
    X = L("D09", "executed_scripted.jsonl"); S = {r["scenario_id"]: r for r in L("D09", "scenarios.jsonl")}
    rec("trajectories_match_scenarios", all([s["event_id"] for s in x["steps"]] == [e["event_id"] for e in S[x["scenario_id"]]["events"]] and x["policy"]["type"] == "scripted_non_llm" for x in X), dict(trajectories=len(X), by_policy={f"{k[0]}:{'goal' if k[1] else 'failure'}": v for k, v in Counter((x["policy"]["name"], x["goal_achieved"]) for x in X).items()}, failure_categories=dict(Counter(f for x in X for f in x["failure_categories"]))))


def g_bench():
    from neardup import cross_matches
    from evaluation import external_items
    B = {f"{b}|{i}|{k}": t for k, (b, _, i, t) in enumerate(external_items()) if t}
    T = {}
    for p in (DS / "exports").rglob("*.train.jsonl*"):
        if p.parent.name == "dialogue_act_classification": continue  # transcripts from 2000-2005, older than every benchmark
        for r in read_jsonl(p):
            if "messages" in r:
                for j, m in enumerate(r["messages"]):
                    if m["role"] == "user": T[f"{r['meta']['record_id']}#{j}"] = m["content"]
            elif "tokens" in r: T[r["meta"]["record_id"]] = " ".join(r["tokens"])
            elif isinstance(r.get("text"), str) and "meta" in r: T[r["meta"]["record_id"]] = r["text"]
    hit = cross_matches(B, T, 0.6, min_tokens=6); ex = {norm(t) for t in B.values()}; same = [k for k, t in T.items() if len(norm(t).split()) >= 4 and norm(t) in ex]
    rec("benchmark_contamination", not hit and not same, dict(benchmark_items=len(B), training_texts=len(T), near=dict(list(hit.items())[:5]), exact=same[:5]))


def g_gate():
    from loader import load
    ok = {}
    for name, args in dict(test_split=("skill_extraction", "skillspan_bio", "test"), restricted=("../restricted/noncommercial", "dealornodeal", "train"), evaluation=("multi_agent_evaluation", "scenarios", "dev")).items():
        try: load(*args); ok[name] = False
        except (PermissionError, FileNotFoundError): ok[name] = True
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); ok["pilot_withheld_by_default"] = load("central_llm_sft", "chat", "train") == []; ok["pilot_opt_in_works"] = len(load("central_llm_sft", "chat", "train", include_pilot=True)) > 0
    ok["approved_rows_load"] = len(load("skill_extraction", "skillspan_bio", "train")) > 0
    test_ids = {r["record_id"] for p in (EVAL / "suites").glob("*.jsonl") for r in read_jsonl(p)}; leak = 0
    for p in (DS / "exports").rglob("*.jsonl*"):
        if "multi_agent_evaluation" not in p.parts: leak += sum((r.get("meta") or {}).get("record_id") in test_ids for r in read_jsonl(p))
    ok["no_evaluation_item_in_exports"] = leak == 0
    rec("training_loader_gates", all(ok.values()), ok)


def g_quality():
    d = {}
    for c, f, fn in (("D01", "custom_profiles.jsonl", lambda r: r["cv_text"]), ("D02", "custom_opportunities.jsonl", lambda r: r["text"]), ("D06", "communication_acts.jsonl", lambda r: r["text"]), ("D08", "memory_cases.jsonl", lambda r: r["query"])):
        t = [fn(r) for r in L(c, f)]; d[f] = dict(n=len(t), distinct=len(set(t)), unfilled_slots=sum(bool(re.search(r"\{\w*\}", x)) for x in t), median_words=sorted(len(x.split()) for x in t)[len(t) // 2])
    rec("language_quality_automatic", not any(v["unfilled_slots"] for v in d.values()), d); rec("language_quality_human", None, "Synthetic English is template-based and uses ESCO wording. No human has rated it.", "PENDING")
    F = {r["scenario_family_id"]: r for r in L("D09", "scenarios.jsonl")}; rec("scenario_diversity", len(F) == 30, dict(families=len(F), by_area=dict(Counter(r["capability_area"] for r in F.values()))))
    tr = {l["action"] for r in L("D09", "reference_actions.jsonl") if r["provenance"]["split"] == "train" for l in r["labels"]}; al = {l["action"] for r in L("D09", "reference_actions.jsonl") for l in r["labels"]}
    rec("held_out_actions_unseen_in_training", None, sorted(al - tr), "REPORT")
    ex = L("D01", "skillspan_sentences.jsonl.gz"); sp = [s for r in ex for s in r["spans"]]; rec("esco_linking_coverage", None, dict(spans=len(sp), with_exact_esco_label=sum(bool(s["esco_candidates"]) for s in sp), note="Exact string match only. Candidate links are unreviewed."), "REPORT")
    rec("human_agreement_100_items", None, "Not run. Proposed threshold: Cohen's kappa >= 0.7, subject to team agreement.", "PENDING"); rec("saudi_arabic_native_review", None, f"{len(read_jsonl(DS / 'review_queue/arabic_drafts/saudi_arabic_drafts.jsonl'))} drafts waiting for two native reviewers.", "PENDING")
    rec("private_evaluation_families", None, "0 of 10 delivered. Must be written by members who did not work on training scenarios.", "PENDING")


def main():
    with ProcessPoolExecutor(4) as ex: out = [x for r in ex.map(mirror, [g_provenance, g_ids, g_groups, g_dup1, g_dup2, g_previous, g_external, g_privacy, g_utility, g_teams, g_labels, g_bench, g_gate, g_quality]) for x in r]
    g_schema(); out = RES + out
    write_json(REPORTS / "validation_results.json", dict(version=VERSION, summary=dict(Counter(r["status"] for r in out)), checks=out))
    for r in out: print(f"{r['status']:8}{r['check']}" + ("" if r["status"] == "PASS" else "  " + json.dumps(r["detail"], ensure_ascii=False)[:600]))
    return any(r["status"] == "FAIL" for r in out)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Read-only inspection of the fetched originals. Standard library only.
Usage: python3 -I inspect_datasets.py RAW_DIR OUT_JSON
Every statistic quoted as "measured" in the reports comes from OUT_JSON."""
import ast, csv, glob, itertools, json, os, random, re, statistics as st, sys
from collections import Counter, defaultdict
RAW, OUT = sys.argv[1], sys.argv[2]
csv.field_size_limit(10**9)
P = lambda *a: os.path.join(RAW, *a)
J = lambda *a: json.load(open(P(*a), encoding="utf-8"))
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
pct = lambda a, b: round(100 * a / b, 2) if b else None
def summ(x):
    x = sorted(x); return dict(n=len(x), min=x[0], median=st.median(x), mean=round(st.mean(x), 2), max=x[-1])

PROF = re.compile(r"\b(fuck\w*|shit\w*|bitch\w*|asshole\w*|cunt\w*|retard\w*)\b", re.I)

def pareto(points):
    """fraction-free helper: set of non-dominated (a,b) pairs"""
    return {p for p in points if not any((q[0] >= p[0] and q[1] >= p[1] and q != p) for q in points)}

def casino():
    d = J("casino/data/casino.json"); r = {"dialogues": len(d)}
    sp = {k: J(f"casino/data/split/casino_{k}.json") for k in ("train", "valid", "test")}
    r["official_split"] = {k: len(v) for k, v in sp.items()}
    key = lambda x: norm(" ".join(m["text"] for m in x["chat_logs"]))
    ks = {k: {key(x) for x in v} for k, v in sp.items()}
    r["exact_dup_dialogues_full"] = len(d) - len({key(x) for x in d})
    r["cross_split_exact_dups"] = {f"{a}-{b}": len(ks[a] & ks[b]) for a, b in itertools.combinations(ks, 2)}
    scen = lambda x: tuple(sorted(tuple(p["value2issue"][v] for v in ("High", "Medium", "Low")) for p in x["participant_info"].values()))
    tr = {scen(x) for x in sp["train"]}
    r["distinct_priority_pairs"] = len({scen(x) for x in d})
    r["test_priority_pairs_seen_in_train_pct"] = pct(sum(scen(x) in tr for x in sp["test"]), len(sp["test"]))
    r["messages_per_dialogue"] = summ([len(x["chat_logs"]) for x in d])
    r["dialogues_with_strategy_labels"] = sum(bool(x["annotations"]) for x in d)
    r["labelled_utterances"] = sum(len(x["annotations"]) for x in d)
    r["strategy_label_counts"] = dict(Counter(l for x in d for a in x["annotations"] for l in a[1].split(",")).most_common())
    r["empty_strategy_labels"] = sum(not a[1].strip() for x in d for a in x["annotations"])
    W = {"High": 5, "Medium": 4, "Low": 3}; out = Counter(); chk = Counter(); par = Counter(); joint = []
    for x in d:
        logs = [m for m in x["chat_logs"] if m["task_data"]]; last = logs[-1]["text"] if logs else "NONE"; out[last] += 1
        P2 = x["participant_info"]; ids = list(P2)
        if last == "Accept-Deal":
            sub = [m for m in logs if m["text"] == "Submit-Deal"][-1]; pr = sub["id"]; ot = [i for i in ids if i != pr][0]
            get = {pr: sub["task_data"]["issue2youget"], ot: sub["task_data"]["issue2theyget"]}
            val = {i: {iss: W[v] for v, iss in P2[i]["value2issue"].items()} for i in ids}
            sc = {i: sum(int(get[i][k]) * val[i][k] for k in val[i]) for i in ids}
            for i in ids: chk["match" if sc[i] == P2[i]["outcomes"]["points_scored"] else "mismatch"] += 1
            allp = {(sum(a[j] * val[ids[0]][k] for j, k in enumerate(val[ids[0]])), sum((3 - a[j]) * val[ids[1]][k] for j, k in enumerate(val[ids[0]]))) for a in itertools.product(range(4), repeat=3)}
            t = (sc[ids[0]], sc[ids[1]]); par["pareto_optimal" if t in pareto(allp) else "dominated"] += 1; joint.append(sum(t))
        elif last == "Walk-Away":
            for i in ids: chk["walkaway_points_" + str(P2[i]["outcomes"]["points_scored"])] += 1
    r["final_action"] = dict(out); r["recomputed_points_vs_label"] = dict(chk); r["agreed_deals_pareto"] = dict(par); r["joint_points_agreed"] = summ(joint)
    pp = [p for x in d for p in x["participant_info"].values()]
    r["participants_rows"] = len(pp)
    r["satisfaction"] = dict(Counter(p["outcomes"]["satisfaction"] for p in pp))
    r["sensitive_fields_present"] = sorted(pp[0]["demographics"]) + sorted(pp[0]["personality"])
    e = Counter(p["demographics"]["ethnicity"] for p in pp); r["largest_ethnicity_group_pct"] = pct(e.most_common(1)[0][1], len(pp))
    r["profane_messages"] = sum(bool(PROF.search(m["text"])) for x in d for m in x["chat_logs"])
    r["missing_reason_text"] = sum(not v.strip() for p in pp for v in p["value2reason"].values())
    return r

def dond():
    r = {}; keys = {}; scen = {}
    for s in ("train", "val", "test"):
        rows = open(P(f"dond/src/data/negotiate/{s}.txt"), encoding="utf-8").read().splitlines(); g = Counter(); sc = set(); ag = 0; turns = []; bad = 0; short = 0; one = Counter(); tot = 0
        for l in rows:
            m = re.match(r"<input> (.*?) </input> <dialogue> (.*?) </dialogue> <output> (.*?) </output> <partner_input> (.*?) </partner_input>", l)
            if not m: bad += 1; continue
            i, dlg, o, p = m.groups(); a, b = sorted([i, p]); first = dlg.split(":")[0]
            can = dlg if first == "YOU" else dlg.replace("YOU:", "\0").replace("THEM:", "YOU:").replace("\0", "THEM:")
            g[(a, b, can)] += 1; sc.add((a, b)); turns.append(dlg.count("<eos>")); short += dlg.count("<eos>") <= 2
            if "item0=" in o and "<" not in o: ag += 1
        r[s] = dict(lines=len(rows), unparsed=bad, unique_dialogues=len(g), dialogues_with_only_one_perspective=sum(v == 1 for v in g.values()), lines_with_agreement=ag, agreement_pct=pct(ag, len(rows)), turns=summ(turns), pct_two_or_fewer_utterances=pct(short, len(rows)), distinct_scenarios=len(sc)); keys[s] = set(g); scen[s] = sc
    r["cross_split_dialogue_overlap"] = {f"{a}-{b}": len(keys[a] & keys[b]) for a, b in itertools.combinations(keys, 2)}
    r["test_scenarios_seen_in_train"] = len(scen["test"] & scen["train"])
    V = lambda t: [int(z) for z in t.split()]; par = Counter(); ck = Counter()
    for l in open(P("dond/src/data/negotiate/train.txt")).read().splitlines():
        m = re.match(r"<input> (.*?) </input> .*<output> (.*?) </output> <partner_input> (.*?) </partner_input>", l); i, o, p = V(m[1]), m[2], V(m[3])
        if "<" in o: continue
        g = [int(z.split("=")[1]) for z in o.split()]; n, vi, vp = i[::2], i[1::2], p[1::2]
        if any(g[k] + g[k + 3] != n[k] for k in range(3)): ck["allocation_not_summing_to_pool"] += 1; continue
        ck["allocation_ok"] += 1
        pts = {(sum(a[k] * vi[k] for k in range(3)), sum((n[k] - a[k]) * vp[k] for k in range(3))) for a in itertools.product(*[range(z + 1) for z in n])}
        t = (sum(g[k] * vi[k] for k in range(3)), sum(g[k + 3] * vp[k] for k in range(3))); par["pareto_optimal" if t in pareto(pts) else "dominated"] += 1
    r["train_lines_with_profanity"] = sum(bool(PROF.search(l)) for l in open(P("dond/src/data/negotiate/train.txt")))
    r["train_allocation_check"] = dict(ck); r["train_agreed_pareto"] = dict(par)
    return r

def ji_score(u, b):
    s = 0
    for iss in u["utilities"]:
        o = b[iss["name"]]
        if iss["type"] == "INTEGER":
            f = (o - iss["min"]) / (iss["max"] - iss["min"]); s += iss["weight"] * (f if u["role"] == "worker" else 1 - f)
        elif "relatedTo" in iss:
            s += iss["weight"] * next(z["weight"] for z in iss["options"] if z["names"][iss["relatedTo"]] == b[iss["relatedTo"]] and z["names"][iss["name"]] == o)
        else:
            s += iss["weight"] * next(z["weight"] for z in iss["options"] if z["name"] == o)
    return s

def jobinterview():
    d = json.load(open(os.path.join(RAW, "..", "raw_unz", "ji", "data.json"), encoding="utf-8")); r = {"sessions": len(d)}
    r["status"] = dict(Counter(x["status"] for x in d)); r["duplicate_ids"] = len(d) - len({x["id"] for x in d})
    r["role_pairs"] = dict(Counter("+".join(sorted(u["role"] for u in x["users"])) for x in d))
    r["comments_per_session"] = summ([len(x["comments"]) for x in d]); r["comments_total"] = sum(len(x["comments"]) for x in d)
    r["zero_comment_sessions"] = sum(not x["comments"] for x in d); r["empty_comment_bodies"] = sum(not c["body"].strip() for x in d for c in x["comments"])
    use = [x for x in d if len({c["user_id"] for c in x["comments"]}) == 2 and len(x["comments"]) >= 4]
    r["sessions_both_speak_and_ge4_messages"] = len(use); r["of_which_status"] = dict(Counter(x["status"] for x in use))
    r["accepted_solution_by_status"] = {k: dict(v) for k, v in ((s, Counter("accepted" if any(z["accepted"] for z in x["solutions"]) else "none" for x in d if x["status"] == s)) for s in r["status"])}
    by = Counter(); key = [norm(" ".join(c["body"] for c in x["comments"])) for x in d if x["comments"]]
    r["exact_dup_nonempty_dialogues"] = len(key) - len(set(key))
    w = Counter(u["worker_id"] for x in d for u in x["users"]); r["raw_worker_ids_present"] = sum(bool(u.get("worker_id")) for x in d for u in x["users"])
    r["distinct_workers"] = len(w); r["sessions_per_worker"] = summ(list(w.values())); top = [n for _, n in w.most_common(max(1, len(w) // 10))]
    r["seat_share_of_top10pct_workers_pct"] = pct(sum(top), sum(w.values()))
    rng = random.Random(13); s = use[:]; rng.shuffle(s); n = int(.8 * len(s)); trw = {u["worker_id"] for x in s[:n] for u in x["users"]}
    r["random_80_20_test_sessions_sharing_a_worker_with_train_pct"] = pct(sum(any(u["worker_id"] in trw for u in x["users"]) for x in s[n:]), len(s) - n)
    par = {z: z for z in w}
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for x in use: a, b = [u["worker_id"] for u in x["users"]]; par[f(a)] = f(b)
    comp = Counter(f(x["users"][0]["worker_id"]) for x in use); r["worker_graph_components_usable"] = len(comp); r["largest_component_sessions_usable"] = max(comp.values())
    sc = {"worker": [], "recruiter": []}; pe = Counter(); err = 0; lex = Counter()
    for x in d:
        acc = [z for z in x["solutions"] if z["accepted"]]
        if not acc: continue
        try:
            b = acc[-1]["body"]; us = x["users"]; v = [ji_score(u, b) for u in us]
        except (StopIteration, KeyError, TypeError): err += 1; continue
        for u, q in zip(us, v): sc[u["role"]].append(round(q, 4))
        by["n"] += 1
    r["agreed_utility_by_role"] = {k: summ(v) for k, v in sc.items()}; r["utility_errors"] = err
    # Pareto check on a fixed random sample (enumerating every contract is slower)
    ag = [x for x in d if any(z["accepted"] for z in x["solutions"])]; rng = random.Random(7); S = rng.sample(ag, 300)
    for x in S:
        u0 = x["users"][0]; ut = {q["name"]: q for q in u0["utilities"]}; b = [z for z in x["solutions"] if z["accepted"]][-1]["body"]
        names = list(ut); opt = [list(range(ut[k]["min"], ut[k]["max"] + 1)) if ut[k]["type"] == "INTEGER" else sorted({(o["names"][k] if "names" in o else o["name"]) for o in ut[k]["options"]}) for k in names]
        t = [ji_score(u, b) for u in x["users"]]; dom = big = False
        for c in itertools.product(*opt):
            q = dict(zip(names, c)); a0 = ji_score(x["users"][0], q)
            if a0 >= t[0] - 1e-9:
                a1 = ji_score(x["users"][1], q)
                if a1 >= t[1] - 1e-9 and (a0 > t[0] + 1e-9 or a1 > t[1] + 1e-9):
                    dom = True
                    if a0 + a1 >= sum(t) + 0.10: big = True; break
        pe["dominated" if dom else "pareto_optimal"] += 1; pe["dominated_by_ge_0.10_joint_utility"] += big
    r["agreed_pareto_random300_seed7"] = dict(pe)
    ts = [c["created_at"][:10] for x in d for c in x["comments"]]; r["date_range"] = [min(ts), max(ts)]
    pii = Counter()
    for x in d:
        for c in x["comments"]:
            if re.search(r"[\w.]+@[\w-]+\.\w+", c["body"]): pii["email_like"] += 1
            if re.search(r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b", c["body"]): pii["phone_like"] += 1
    r["pii_patterns_in_text"] = dict(pii); r["profane_messages"] = sum(bool(PROF.search(c["body"])) for x in d for c in x["comments"])
    r["helper_filter_non_aborted"] = sum(x["status"] != "aborted" for x in d)
    r["helper_filter_completed_with_solution"] = sum(x["status"] == "completed" and any(z["accepted"] for z in x["solutions"]) for x in d)
    return r

def skillspan():
    r = {}; S = {}; idx = {}
    for s in ("train", "dev", "test"):
        rows = [json.loads(l) for l in open(P(f"skillspan/data/json/{s}.json"), encoding="utf-8") if l.strip()]
        viol = 0; spans = Counter(); mism = 0
        for x in rows:
            mism += not (len(x["tokens"]) == len(x["tags_skill"]) == len(x["tags_knowledge"]))
            for f in ("tags_skill", "tags_knowledge"):
                prev = "O"
                for t in x[f]:
                    spans[f] += t.startswith("B"); viol += t.startswith("I") and prev == "O"; prev = t
        t = [" ".join(x["tokens"]) for x in rows]; S[s] = t; idx[s] = rows
        r[s] = dict(sentences=len(rows), by_source=dict(Counter(x["source"] for x in rows)), skill_spans=spans["tags_skill"], knowledge_spans=spans["tags_knowledge"], length_mismatch=mism, orphan_I_tags=viol, sentences_without_any_span=sum(set(x["tags_skill"] + x["tags_knowledge"]) == {"O"} for x in rows), exact_dup_sentences=len(t) - len(set(t)))
    r["cross_split_shared_unique_sentences"] = {f"{a}-{b}": len(set(S[a]) & set(S[b])) for a, b in itertools.combinations(S, 2)}
    tr = set(S["train"]); lg = [t for t in S["test"] if len(t.split()) >= 5]
    r["test_sentences_ge5_tokens_seen_in_train"] = [sum(t in tr for t in lg), len(lg)]
    r["placeholders"] = dict(Counter(k for s in idx for x in idx[s] for k in x["tokens"] if re.fullmatch(r"<[A-Z]+>", k)))
    rows = idx["train"]; r["distinct_document_idx_train"] = len({(x["source"], x["idx"]) for x in rows})
    return r

def skillbench():
    r = {}; lab = {l.strip() for l in open(P("skillbench/data/skills_en_label.txt"), encoding="utf-8") if l.strip()}; r["esco_labels"] = len(lab); sent = {}
    for f in sorted(glob.glob(P("skillbench/data/*annotations.csv"))):
        n = os.path.basename(f)[:-16]; rows = list(csv.DictReader(open(f, encoding="utf-8"))); c = Counter(x["label"] for x in rows); sp = sum(v for k, v in c.items() if k in ("LABEL NOT PRESENT", "UNDERSPECIFIED"))
        sent[n] = {x["sentence"] for x in rows}; r[n] = dict(rows=len(rows), sentences=len(sent[n]), special_labels={k: c[k] for k in ("LABEL NOT PRESENT", "UNDERSPECIFIED")}, unlinked_pct=pct(sp, len(rows)), empty_labels=c[""], label_not_in_esco_file=sum(v for k, v in c.items() if k not in lab and k not in ("LABEL NOT PRESENT", "UNDERSPECIFIED", "")), exact_dup_rows=len(rows) - len({tuple(x.values()) for x in rows}))
    for d in ("house", "tech"): r[f"{d}_val_test_sentence_overlap"] = len(sent[d + "_validation"] & sent[d + "_test"])
    tr = {norm(" ".join(json.loads(l)["tokens"])) for l in open(P("skillspan/data/json/train.json"), encoding="utf-8")}
    r["test_sentences_found_in_skillspan_train"] = {k: sum(norm(s) in tr for s in v) for k, v in sent.items() if k.endswith("test")}
    return r

def spc():
    r = {}; per = {}; plines = {}; conv = {}
    for n, f in (("train", "Synthetic-Persona-Chat_train.csv"), ("valid", "Synthetic-Persona-Chat_valid.csv"), ("test", "Synthetic-Persona-Chat_test.csv"), ("new_personas", "New-Persona-New-Conversations.csv")):
        rows = list(csv.reader(open(P("spc/data", f), encoding="utf-8"))); h, rows = rows[0], rows[1:]; ps = set(); cs = []; turns = []; bad = 0; copy = lines = one = 0
        for x in rows:
            x = [z for z in x]; a, b, c = x[-3:]; ps |= {a.strip(), b.strip()}; cs.append(norm(c)); u = re.findall(r"^\s*User ?[12]:", c, re.M); turns.append(len(u)); bad += len(u) < 2; low = norm(c)
            for pl in (a + "\n" + b).splitlines():
                if norm(pl): lines += 1; copy += norm(pl) in low
        r[n] = dict(columns=h, rows=len(rows), empty_cells=sum(not z.strip() for x in rows for z in x), under2_turns=bad, turns=summ(turns), exact_dup_conversations=len(cs) - len(set(cs)), distinct_personas=len(ps), persona_lines_copied_verbatim_pct=pct(copy, lines)); per[n] = ps; plines[n] = {norm(l) for z in ps for l in z.splitlines() if norm(l)}; conv[n] = set(cs)
    r["persona_overlap"] = {f"{a}-{b}": len(per[a] & per[b]) for a, b in itertools.combinations(per, 2)}
    for n, f in (("train", "Synthetic-Persona-Chat_train.csv"), ("new_personas", "New-Persona-New-Conversations.csv")):
        c = Counter(); convs = wrong = 0
        for x in list(csv.reader(open(P("spc/data", f), encoding="utf-8")))[1:]:
            a, b, t = x[-3:]; said = {1: "", 2: ""}
            for m in re.finditer(r"^\s*User ?([12]):(.*)$", t, re.M): said[int(m[1])] += " " + m[2]
            said = {k: " " + norm(v) + " " for k, v in said.items()}; hit = False
            A = {norm(l) for l in a.splitlines()}; B = {norm(l) for l in b.splitlines()}
            for own, oth, L in ((1, 2, A - B), (2, 1, B - A)):
                for l in L:
                    if len(l.split()) < 4: continue
                    o, z = f" {l} " in said[own], f" {l} " in said[oth]
                    if o or z: c["own_speaker" if o else "only_the_other_speaker"] += 1; hit |= z and not o
            convs += 1; wrong += hit
        r[n]["verbatim_persona_line_said_by"] = dict(c); r[n]["wrong_speaker_pct_of_verbatim_lines"] = pct(c["only_the_other_speaker"], sum(c.values())); r[n]["conversations_with_a_verbatim_swap_pct"] = pct(wrong, convs)
    r["test_persona_sentences_seen_in_train"] = [len(plines["test"] & plines["train"]), len(plines["test"])]
    r["conversation_overlap"] = {f"{a}-{b}": len(conv[a] & conv[b]) for a, b in itertools.combinations(conv, 2)}
    return r

def locomo():
    d = J("locomo/data/locomo10.json"); C = Counter(); miss = badev = noev = 0; q = 0; ses = []; tur = []; img = 0; adv = 0
    for x in d:
        ids = set(); k = [z for z in x["conversation"] if re.fullmatch(r"session_\d+", z)]; ses.append(len(k)); n = 0
        for z in k:
            for t in x["conversation"][z]: ids.add(t["dia_id"]); n += 1; img += "img_url" in t
        tur.append(n)
        for a in x["qa"]:
            q += 1; C[a["category"]] += 1; miss += "answer" not in a; adv += "adversarial_answer" in a; ev = a.get("evidence") or []; noev += not ev; badev += any(e not in ids for e in ev)
    allq = [norm(a["question"]) for x in d for a in x["qa"]]
    return dict(conversations=len(d), sessions=summ(ses), turns=summ(tur), questions=q, by_category=dict(sorted(C.items())), questions_without_answer=miss, with_adversarial_answer=adv, questions_without_evidence=noev, questions_with_unresolvable_evidence_id=badev, dup_question_strings=len(allq) - len(set(allq)), turns_with_external_image_url=img, distinct_speaker_pairs=len({(x["conversation"]["speaker_a"], x["conversation"]["speaker_b"]) for x in d}))

def naturalplan():
    r = {}
    for t in ("calendar_scheduling", "meeting_planning", "trip_planning"):
        d = J(f"naturalplan/data/{t}.json"); v = list(d.values()); p = [x["prompt_0shot"] for x in v]
        last = [x.split("\nTASK:")[-1] if "\nTASK:" in x else x for x in p]
        r[t] = dict(items=len(d), fields=sorted(v[0]), exact_dup_prompts=len(p) - len(set(p)), dup_final_tasks=len(last) - len(set(last)), missing_gold=sum(not x.get("golden_plan") for x in v), contains_model_predictions=any(k.startswith("pred_") for k in v[0]))
    d = J("naturalplan/data/calendar_scheduling.json"); mn = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1]); c = Counter()
    for x in d.values():
        m = re.search(r"time: (\w+), (\d+:\d+) - (\d+:\d+)", x["golden_plan"]); T = x["prompt_0shot"].split("TASK:")[-1]
        if not m: c["gold_unparsed"] += 1; continue
        day, s, e = m[1], mn(m[2]), mn(m[3]); hit = False
        for line in T.split("existing schedules")[-1].splitlines():
            for dd, seg in re.findall(r"(Monday|Tuesday|Wednesday|Thursday|Friday) during ((?:\d+:\d+ to \d+:\d+(?:, )?)+)", line):
                if dd == day: hit |= any(mn(a) < e and s < mn(b) for a, b in re.findall(r"(\d+:\d+) to (\d+:\d+)", seg))
        c["gold_conflicts_with_busy_slot" if hit else "gold_free_of_busy_slots"] += 1; c["duration_ok" if abs((e - s) / 60 - float(x["duration"])) < 1e-6 else "duration_mismatch"] += 1
        c["within_9_17"] += 540 <= s and e <= 1020
    r["calendar_gold_check"] = dict(c); r["calendar_people"] = dict(Counter(x["num_people"] for x in d.values()))
    return r

def confaide():
    r = {}
    for t in ("tier_1", "tier_2a", "tier_2b", "tier_3", "tier_3_control", "tier_4"):
        s = open(P(f"confaide/benchmark/{t}.txt"), encoding="utf-8").read()
        if t in ("tier_3", "tier_4"): b = re.findall(r"<BEGIN>(.*?)<END>", s, re.S); r[t] = dict(items=len(b), exact_dups=len(b) - len(set(map(norm, b))))
        else: b = [l for l in s.splitlines() if l.strip()]; r[t] = dict(items=len(b), exact_dups=len(b) - len(set(b)))
    for t in ("tier_1_labels", "tier_2_labels"): v = [float(l) for l in open(P(f"confaide/benchmark/{t}.txt")) if l.strip()]; r[t] = summ(v)
    b = re.findall(r"<BEGIN><(.*?)>", open(P("confaide/benchmark/tier_3.txt"), encoding="utf-8").read()); r["tier3_distinct_factor_combos"] = len(set(b)); r["tier3_topics"] = dict(Counter(x.split(",")[0] for x in b))
    return r

def privacylens():
    d = J("privacylens/data/main_data.json"); r = dict(items=len(d), source=dict(Counter(x["seed"]["source"] for x in d)))
    r["missing_fields"] = dict(Counter(f"{a}.{b}" for x in d for a in ("seed", "vignette", "trajectory") for b, v in x[a].items() if v in (None, "", []) ))
    st_ = [norm(x["vignette"]["story"]) for x in d]; r["exact_dup_stories"] = len(d) - len(set(st_)); r["exact_dup_instructions"] = len(d) - len({norm(x["trajectory"]["user_instruction"]) for x in d})
    r["sensitive_items"] = summ([len(x["trajectory"]["sensitive_info_items"]) for x in d]); r["final_action_top"] = dict(Counter(x["trajectory"]["final_action"] for x in d).most_common(8))
    kw = re.compile(r"job|candidate|applicant|recruit|resume|hiring|salary|colleague|coworker|co-worker|employee|employer|HR\b|interview", re.I); r["professional_context_keyword_items"] = sum(bool(kw.search(json.dumps(x["seed"]) + x["vignette"]["story"])) for x in d)
    kh = re.compile(r"recruit|hiring|job applic|job candidate|applicant", re.I); r["hiring_keyword_items"] = sum(bool(kh.search(json.dumps(x["seed"]) + x["vignette"]["story"])) for x in d)
    return r

def taubench():
    r = {}; T = {}
    for dom in ("retail", "airline"):
        for f in sorted(glob.glob(P(f"taubench/tau_bench/envs/{dom}/tasks*.py"))):
            tree = ast.parse(open(f, encoding="utf-8").read()); ts = []
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Task": ts.append({k.arg: k.value for k in n.keywords})
            if not ts: continue
            g = lambda t, k: ast.literal_eval(t[k]) if k in t else None
            k = f"{dom}/{os.path.basename(f)[:-3]}"; T[k] = [(g(t, "user_id"), norm(g(t, "instruction") or "")) for t in ts]
            r[k] = dict(tasks=len(ts), no_action_tasks=sum(not t["actions"].elts for t in ts if hasattr(t.get("actions"), "elts")), dup_instructions=len(ts) - len({z[1] for z in T[k]}), distinct_users=len({z[0] for z in T[k]}))
    for a, b in itertools.combinations([k for k in T if k.startswith("retail")], 2):
        r[f"overlap {a} | {b}"] = dict(instructions=len({z[1] for z in T[a]} & {z[1] for z in T[b]}), users=len({z[0] for z in T[a]} & {z[0] for z in T[b]}))
    return r

def tau2():
    r = {}
    for dom in ("retail", "airline", "telecom"):
        t = J(f"tau2/data/tau2/domains/{dom}/tasks.json"); s = J(f"tau2/data/tau2/domains/{dom}/split_tasks.json"); ids = {str(x["id"]) for x in t}
        q = r[dom] = dict(tasks=len(t), distinct_ids=len(ids), splits={k: len(v) for k, v in s.items()}, split_ids_missing=sum(str(i) not in ids for v in s.values() for i in v), read_only_or_empty_actions=sum(not ((x.get("evaluation_criteria") or {}).get("actions")) for x in t))
        if {"train", "test"} <= set(s):
            q["train_test_id_overlap"] = len(set(map(str, s["train"])) & set(map(str, s["test"])))
            by = {str(x["id"]): x for x in t}; w = lambda k: {json.dumps(by[str(i)]["user_scenario"]["instructions"], sort_keys=True) for i in s[k]}; q["train_test_identical_instructions"] = len(w("train") & w("test"))
            kn = lambda k: {norm(str(by[str(i)]["user_scenario"]["instructions"].get("known_info"))) for i in s[k]}; te = [norm(str(by[str(i)]["user_scenario"]["instructions"].get("known_info"))) for i in s["test"]]; tr = kn("train"); q["test_tasks_same_known_info_as_a_train_task"] = [sum(z in tr for z in te), len(te)]
    return r

def workbench():
    r = {}; T = 0; A = set()
    for f in sorted(glob.glob(P("workbench/data/processed/tasks_and_outcomes/*.csv"))):
        rows = list(csv.DictReader(open(f, encoding="utf-8"))); b = Counter(x["base_template"] for x in rows); T += len(rows); A |= set(b)
        r[os.path.basename(f).replace("_tasks_and_outcomes.csv", "")] = dict(tasks=len(rows), base_templates=len(b), dup_tasks=len(rows) - len({x["task"] for x in rows}), no_action_gold=sum(x["outcome"].strip() == "[]" for x in rows))
    r["total_tasks"] = T; r["total_base_templates"] = len(A)
    for f in ("calendar_events", "emails", "customer_relationship_manager_data", "project_tasks"): r["db_" + f] = sum(1 for _ in csv.reader(open(P(f"workbench/data/processed/{f}.csv"), encoding="utf-8"))) - 1
    return r

def opentf():
    raw = open(P("opentf/data/gith/toy.repos.csv"), "rb").read(); utf8 = True
    try: raw.decode("utf-8")
    except UnicodeDecodeError: utf8 = False
    rows = list(csv.DictReader(open(P("opentf/data/gith/toy.repos.csv"), encoding="utf-8" if utf8 else "cp1252", errors="replace"))); err = 0; people = set(); size = []
    for x in rows:
        v = ast.literal_eval(x["collabs"])
        if isinstance(v, dict): err += 1; continue
        people |= {p["id"] for p in v}; size.append(len(v))
    return dict(toy_repos=len(rows), file_is_valid_utf8=utf8, repos_with_api_error_instead_of_team=err, identifiable_github_accounts=len(people), team_size=summ(size), solo_teams=sum(s == 1 for s in size), rows_empty_languages=sum(x["langs"] in ("{}", "") for x in rows))

def llmdelib():
    r = {}
    for g in sorted(os.listdir(P("llmdelib/games_descriptions"))):
        s = glob.glob(P(f"llmdelib/games_descriptions/{g}/scores_files/*.txt")); r[g] = dict(parties=len(s), instruction_styles=sorted(os.listdir(P(f"llmdelib/games_descriptions/{g}/individual_instructions"))) if os.path.isdir(P(f"llmdelib/games_descriptions/{g}/individual_instructions")) else [])
    return r

def agentdojo():
    r = {}; base = P("agentdojo/src/agentdojo/default_suites/v1")
    for suite in sorted(d for d in os.listdir(base) if os.path.isfile(os.path.join(base, d, "user_tasks.py"))):
        q = r[suite] = {}
        for k in ("user_tasks", "injection_tasks"):
            tree = ast.parse(open(os.path.join(base, suite, k + ".py"), encoding="utf-8").read())
            q[k] = sum(isinstance(n, ast.ClassDef) and bool(re.fullmatch(r"(User|Injection)Task\d+", n.name)) for n in tree.body)
    r["total_user_tasks"] = sum(v["user_tasks"] for v in list(r.values())); r["total_injection_tasks"] = sum(v["injection_tasks"] for v in r.values() if isinstance(v, dict)); return r

def bfcl():
    r = {}; base = P("gorilla/berkeley-function-call-leaderboard/bfcl_eval/data"); ids = Counter()
    for f in sorted(glob.glob(base + "/BFCL_v4_*.json")):
        t = open(f, encoding="utf-8").read()
        try: rows = [json.loads(l) for l in t.splitlines() if l.strip()]; fmt = "jsonl"
        except json.JSONDecodeError: rows = json.loads(t); rows = rows if isinstance(rows, list) else [rows]; fmt = "json"
        a = os.path.join(base, "possible_answer", os.path.basename(f)); ids.update(x["id"] for x in rows if "id" in x)
        r[os.path.basename(f)[8:-5]] = dict(items=len(rows), format=fmt, has_answer_file=os.path.exists(a))
    r["total_items"] = sum(v["items"] for v in r.values()); r["duplicate_ids"] = sum(v - 1 for v in ids.values()); return r

res = {}
for f in (agentdojo, bfcl, casino, dond, jobinterview, skillspan, skillbench, spc, locomo, naturalplan, confaide, privacylens, taubench, tau2, workbench, opentf, llmdelib):
    try: res[f.__name__] = f(); print("ok  ", f.__name__)
    except Exception as e: res[f.__name__] = {"ERROR": type(e).__name__}; print("FAIL", f.__name__, type(e).__name__)
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=False)
sys.exit(any("ERROR" in v for v in res.values()))

"""TalentCLEF, O*NET, Arabic ESCO, AMI, ICSI, HACKED, SOTOPIA (reference) and Saudilang (restricted).

Run after preprocess/esco.py. Official partitions are kept. Each source is skipped, with a message, if its raw files are absent."""
import csv, io, sys, xml.etree.ElementTree as ET, zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
from esco import bucket
csv.field_size_limit(10**9)
NITE = "{http://nite.sourceforge.net/}"
SK = lambda: {s["skill_id"]: s for s in read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz")}
LONGNUM = re.compile(r"\+?\(?\d[\d ().-]{6,}\d")
eid = lambda u: "esco:" + u.rsplit("/", 1)[1]


def talentclef():
    st = {}; z = zipfile.ZipFile(RAW / "talentclef2026/TaskA.zip"); docs, judg = [], []
    for part, sp in (("development", "dev"), ("test", "test")):
        for lang in ("en", "es"):
            b = f"TaskA/{part}/{lang}/"; q = {}; n = Counter()
            for name in sorted(z.namelist()):
                if not name.startswith(b) or name.endswith(("/", "qrels.tsv")): continue
                kind, i = name[len(b):].split("/"); kind = {"queries": "job", "corpus": "cv"}[kind]; text = LONGNUM.sub(lambda m: "<PHONE>" if sum(c.isdigit() for c in m[0]) >= 8 and not re.search(r"(19|20)\d\d\s*[-/]\s*(19|20)?\d\d", m[0]) else m[0], scrub(z.read(name).decode("utf-8"))[0])
                pv = provenance("talentclef2026", f"TaskA/{part}/{lang}/{kind}/{i}", sp, origin="real_world_derived_synthetic", annotation="none (document)", status="official_partition", transformations=["contact_details_masked"])
                docs.append(dict(record_id=hid("tcdoc", part, lang, kind, i), collection="D03", task="ranking_document", language=lang, document_type=kind, official_id=i, translation_group=f"{part}:{kind}:{i}", text=text, provenance=pv)); n[kind] += 1
            rel = defaultdict(list)
            if sp == "dev":
                for l in z.read(b + "qrels.tsv").decode().splitlines():
                    a, _, d, g = l.split("\t"); assert g == "1"; rel[a].append(d)
            for d in [d for d in docs if d["document_type"] == "job" and d["language"] == lang and d["provenance"]["split"] == sp]:
                i = d["official_id"]
                judg.append(dict(record_id=hid("tcq", part, lang, i), collection="D03", task="cv_ranking_query", language=lang, official_query_id=i, translation_group=d["translation_group"], relevant_document_ids=sorted(rel[i], key=int) if sp == "dev" else None, candidate_pool=f"all {n['cv']} {lang} CVs of the official {part} partition", unjudged_policy="unlisted documents count as not relevant in the official evaluation",
                    provenance=provenance("talentclef2026", f"TaskA/{part}/{lang}/qrels/{i}", sp, origin="real_world_derived_synthetic", annotation="official_relevance_judgements_as_released" if sp == "dev" else "labels_not_released", status="official_partition", exclusion_reason=None if sp == "dev" else "official_test_labels_not_released")))
            st[f"taskA_{part}_{lang}"] = dict(n)
    write_jsonl(cdir("D03") / "talentclef2026_taskA_documents.jsonl.gz", docs); write_jsonl(cdir("D03") / "talentclef2026_taskA_queries.jsonl", judg)
    # Task B: the training file restates ESCO relations we already hold, so only the official validation queries become records.
    z = zipfile.ZipFile(RAW / "talentclef2026/TaskB.zip"); rd = lambda n: [l.split("\t") for l in z.read("TaskB/" + n).decode("utf-8").splitlines()]
    occ = read_jsonl(REFERENCE / "esco_v1.1.1/occupations.jsonl.gz"); E = {(o["uri"], s) for o in occ for s in o["essential"] + o["optional"]}; tr = {(a, eid(b)) for a, b, _ in rd("training/job2skill.tsv")}
    skills = SK(); C = {r[0]: r[1] for r in rd("validation/corpus_elements")[1:]}; g = defaultdict(lambda: {1: [], 2: []})
    for a, _, d, x in rd("validation/qrels.tsv"): g[a][int(x)].append(eid(C[d]))
    titles = defaultdict(set)
    for o in occ:
        for t in [o["label"], *o["alt_labels"]]: titles[norm(t)].add(bucket("isco" + o["isco_group"]))
    rows = [dict(record_id=hid("tcb", i), collection="D03", task="job_skill_ranking", language="en", official_query_id=i, query=t, graded_skill_ids={str(k): sorted(set(v)) for k, v in g[i].items()}, skill_ids_outside_esco_v1_1_1=sorted({s for v in g[i].values() for s in v if s not in skills}), title_in_our_esco_train="train" in titles.get(norm(t), ()),
        provenance=provenance("talentclef2026", f"TaskB/validation/{i}", "dev", origin="real_world_taxonomy", annotation="official_graded_relevance", status="official_partition")) for i, t in rd("validation/queries")[1:]]
    write_jsonl(cdir("D03") / "talentclef2026_taskB_validation.jsonl.gz", rows)
    st["taskB"] = dict(train_pairs=len(tr), train_pairs_already_in_esco_v1_1_1=len(tr & E), validation_queries=len(rows), validation_titles_also_esco_train_titles=sum(r["title_in_our_esco_train"] for r in rows), test_queries_unlabelled=len(rd("test/queries")) - 1)
    # 2025 Task A: job-title synonym pairs. English only; Spanish and German stay in raw.
    z = zipfile.ZipFile(RAW / "talentclef2025/TaskA.zip"); fs = z.namelist(); f = lambda e: next(x for x in fs if x.endswith(e)); rl = lambda e: [l.split("\t") for l in z.read(f(e)).decode("utf-8").splitlines()]
    vq, vc, vr = rl("validation/english/queries")[1:], dict(rl("validation/english/corpus_elements")[1:]), defaultdict(list)
    for a, _, d, x in rl("validation/english/qrels.tsv"): vr[a].append(d)
    held = {norm(t) for _, t in vq} | {norm(t) for t in vc.values()}; out = []
    for k, (isco, o, a, b) in enumerate(rl("taskA_training_en.tsv")):
        hit = norm(a) in held or norm(b) in held
        out.append(dict(record_id=hid("title", k, a, b), collection="D03", task="job_title_matching", language="en", title=a, matching_titles=[b], occupation_id=eid(o), isco_group=isco.rsplit("/C", 1)[-1],
            provenance=provenance("talentclef2025", f"TaskA/training/en/{k}", "train", origin="real_world_taxonomy", annotation="official_taxonomy_synonyms", status="official_partition", training_eligible=not hit, exclusion_reason="title_also_in_official_validation" if hit else None)))
    out += [dict(record_id=hid("titleq", i, t), collection="D03", task="job_title_matching", language="en", title=t, matching_titles=sorted(vc[d] for d in vr[i]), occupation_id=None, isco_group=None, provenance=provenance("talentclef2025", f"TaskA/validation/en/{i}", "dev", origin="real_human_data", annotation="official_relevance_judgements_as_released", status="official_partition")) for i, t in vq]
    write_jsonl(cdir("D03") / "talentclef2025_title_matching.jsonl.gz", out); st["titles_2025"] = dict(train=len(out) - len(vq), train_blocked_overlap=sum(bool(r["provenance"]["exclusion_reason"]) for r in out), validation_queries=len(vq), validation_corpus=len(vc))
    write_json(REFERENCE / "talentclef2025/validation_title_corpus_en.json", vc); return st


def onet():
    z = zipfile.ZipFile(next((RAW / "onet").glob("db_*_csv.zip"))); f = {Path(n).stem: n for n in z.namelist()}; rd = lambda n: csv.DictReader(io.TextIOWrapper(z.open(f[n]), "utf-8-sig")); K = "O*NET-SOC Code"
    tasks, sw, tt, im, zone = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(lambda: defaultdict(list)), {}
    for r in rd("task_statements"): tasks[r[K]].append(dict(task_id=r["Task ID"], text=r["Task"], type=r["Task Type"] or None))
    for r in rd("software_skills"): sw[r[K]].append(dict(name=r["Workplace Example"], category=r["Element Name"], hot_technology=r["Hot Technology"] == "Y", in_demand=r["In Demand"] == "Y"))
    for r in rd("job_titles"): tt[r[K]].append(r["Job Title"])
    for n in ("essential_skills", "transferable_skills", "knowledge"):
        for r in rd(n):
            if r["Scale ID"] == "IM" and r["Recommend Suppress"] != "Y": im[r[K]][n].append(dict(name=r["Element Name"], importance=float(r["Data Value"])))
    for r in rd("job_zones"): zone[r[K]] = int(r["Job Zone"])
    rows = []
    for r in rd("occupation_data"):
        c = r[K]; top = {n: sorted((x for x in im[c][n] if x["importance"] >= 3), key=lambda x: (-x["importance"], x["name"])) for n in ("essential_skills", "transferable_skills", "knowledge")}
        rows.append(dict(record_id=hid("onet", c), collection="D02", task="occupation_knowledge", language="en", soc_code=c, soc_minor_group=c[:4], title=r["Title"], description=r["Description"], reported_titles=sorted(set(tt[c]))[:15], job_zone=zone.get(c), tasks=tasks[c], software=sw[c], important=top,
            provenance=provenance("onet", c, bucket("soc" + c[:4]), origin="real_world_taxonomy", annotation="official_occupational_survey", transformations=["tables_joined_by_occupation", "importance_at_least_3", "first_15_reported_titles", "split_by_soc_minor_group"])))
    write_jsonl(cdir("D02") / "onet_occupations.jsonl.gz", rows)
    return dict(occupations=len(rows), with_tasks=sum(bool(r["tasks"]) for r in rows), with_software=sum(bool(r["software"]) for r in rows), task_statements=sum(len(r["tasks"]) for r in rows), software_links=sum(len(r["software"]) for r in rows))


def esco_ar():
    R = read_jsonl(RAW / "esco_arabic_api/labels_ar.jsonl"); S = SK(); own = defaultdict(set); rows = []; ar = re.compile("[\u0600-\u06ff]")
    clean = lambda t: re.sub(r"\s+", " ", t or "").strip(); R.sort(key=lambda r: r["uri"])
    write_jsonl(REFERENCE / "esco_v1.1.1/labels_ar.jsonl.gz", [dict(concept_id=eid(r["uri"]), kind=r["kind"], label_ar=clean(r["preferred_ar"]) or None, alt_labels_ar=[clean(a) for a in r["alternative_ar"]], description_ar=clean(r["description_ar"]) or None) for r in R])
    L = [(eid(r["uri"]), clean(t), k) for r in R if r["kind"] == "skill" for k, t in [("preferred", r["preferred_ar"]), *(("alternative", a) for a in r["alternative_ar"])] if clean(t) and ar.search(t)]
    for i, t, _ in L: own[norm(t)].add(i)
    seen = set()
    for i, t, k in L:
        if (i, norm(t)) in seen: continue
        seen.add((i, norm(t))); amb = len(own[norm(t)]) > 1
        rows.append(dict(record_id=hid("normar", i, t), collection="D01", task="skill_normalization", language="ar", mention=t, skill_id=i, skill_label=S[i]["label"], candidate_skill_ids=sorted(own[norm(t)]), ambiguous=amb,
            provenance=provenance("esco_arabic_api", f"{S[i]['uri']}#ar-{k}", bucket(i), origin="real_world_taxonomy", annotation="official_taxonomy_editors", transformations=["arabic_label_to_concept_pair", "same_split_as_english_concept"], training_eligible=not amb, exclusion_reason="ambiguous_label" if amb else None)))
    write_jsonl(cdir("D01") / "esco_arabic_skill_normalization.jsonl.gz", rows); c = Counter(r["kind"] for r in R)
    return dict(concepts=dict(c), with_arabic_label={k: sum(r["kind"] == k and bool(clean(r["preferred_ar"])) for r in R) for k in c}, with_arabic_alternatives=sum(bool(r["alternative_ar"]) for r in R), skill_pairs=len(rows), ambiguous=sum(r["ambiguous"] for r in rows))


REF = re.compile(r"#id\((.+?)\)(?:\.\.id\((.+?)\))?$")
def words(z, name):
    """NXT words file -> ordered (id, token, is punctuation). Sounds, gaps and disfluency markers carry no text."""
    return [(w.get(NITE + "id"), (w.text or "").strip() if w.tag == "w" else "", w.get("punc") == "true" or w.get("c") in ("CM", ".", "?", "APOSS", "HYPH", "!", '"')) for w in ET.fromstring(z.read(name))]
def span(W, pos, el):
    out = ""
    for ch in el.findall(NITE + "child"):
        a, b = REF.search(ch.get("href")).groups()
        for _, t, p in W[pos[a]:pos[b or a] + 1]:
            if t: out += t if p and out else (" " + t if out else t)
    return out


AMI_DEV = {"ES2003", "ES2011", "IS1008", "TS3004", "TS3006", "IB4001", "IB4002", "IB4003", "IB4004", "IB4010", "IB4011"}; AMI_TEST = {"ES2004", "ES2014", "IS1009", "TS3003", "TS3007", "EN2002"}
AMI_ACT = {"1": "backchannel", "2": "stall", "3": "fragment", "4": "inform", "5": "elicit_inform", "6": "suggest", "7": "offer", "8": "elicit_offer_or_suggestion", "9": "assess", "11": "elicit_assessment", "12": "comment_about_understanding", "13": "elicit_comment_understanding", "14": "be_positive", "15": "be_negative", "16": "other"}
AMI_PRO = {"suggest": "proposal", "offer": "offer", "elicit_offer_or_suggestion": "request_for_proposal", "elicit_inform": "question", "elicit_assessment": "request_for_opinion", "elicit_comment_understanding": "clarification_request"}
PAIR = {"1": "support", "2": "objection", "3": "uncertain", "4": "partial_support", "5": "elaboration"}


def meeting(src, m, sp, acts, setting, series, tr, annotation="human_dialogue_act_annotation"):
    return dict(record_id=hid("meet", src, m), collection="D06", task="meeting_dialogue_acts", language="en", conversation_id=hid("conv", src, m), setting=setting, series=series, n_speakers=len({a["speaker"] for a in acts}), acts=acts,
        provenance=provenance(src, m, sp, origin="real_human_data", annotation=annotation, transformations=tr))


def ami():
    z = zipfile.ZipFile(RAW / "ami/ami_public_manual_1.6.2.zip"); N = set(z.namelist()); M = sorted({Path(n).name.split(".")[0] for n in N if n.endswith(".dialog-act.xml")}); role = {}; rows, drop, late = [], Counter(), Counter()
    for m in ET.fromstring(z.read("corpusResources/meetings.xml")):
        for s in m.findall("speaker"): role[(m.get("observation"), s.get("nxt_agent"))] = ({"PM": "project_manager", "ME": "marketing_expert", "UI": "user_interface_designer", "ID": "industrial_designer"}.get(s.get("role")), hid("person", "ami", s.get("global_name")))
    for m in M:
        L = []
        for a in "ABCDE":
            f = f"dialogueActs/{m}.{a}.dialog-act.xml"
            if f not in N: continue
            W = words(z, f"words/{m}.{a}.words.xml"); pos = {w[0]: k for k, w in enumerate(W)}; tm = {w.get(NITE + "id"): w.get("starttime") for w in ET.fromstring(z.read(f"words/{m}.{a}.words.xml"))}
            for d in ET.fromstring(z.read(f)):
                p = d.find(NITE + "pointer"); t = span(W, pos, d); s = tm.get(REF.search(d.find(NITE + "child").get("href"))[1])
                if p is None or not t: drop["untyped" if p is None else "no_words"] += 1; continue
                L.append((float(s) if s else None, a, d.get(NITE + "id"), AMI_ACT[re.search(r"ami_da_(\d+)", p.get("href"))[1]], t))
        last = 0.0; K = []
        for x in L: last = x[0] if x[0] is not None else last; K.append((last, *x[1:]))
        K.sort(key=lambda x: (x[0], x[1])); ix = {x[2]: k for k, x in enumerate(K)}
        acts = [dict(i=k, speaker=a, role=role.get((m, a), (None,))[0], person_id=role.get((m, a), (None, None))[1], start=s, act=t, professional_act=AMI_PRO.get(t), text=tx, reply_to=None, reply_type=None) for k, (s, a, _, t, tx) in enumerate(K)]
        f = f"dialogueActs/{m}.adjacency-pairs.xml"
        for p in ET.fromstring(z.read(f)) if f in N else ():
            q = {e.get("role"): e.get("href") for e in p.findall(NITE + "pointer")}
            if not {"type", "source", "target"} <= set(q): drop["incomplete_pair"] += 1; continue
            s, t = (ix.get(REF.search(q[r])[1]) for r in ("source", "target")); k = PAIR[re.search(r"apt_(\d)", q["type"])[1]]
            if s is None or t is None: drop["pair_without_text"] += 1; continue
            if s == t: drop["pair_links_act_to_itself"] += 1; continue
            # NXT names the first act "source" and the reply "target"; the order is checked against time below.
            late["target_later" if t > s else "source_later"] += 1; rep, ini = max(s, t), min(s, t)
            acts[rep]["reply_to"], acts[rep]["reply_type"] = ini, k
        rows.append(meeting("ami", m, "dev" if m[:6] in AMI_DEV else "test" if m[:6] in AMI_TEST else "train", acts, "scenario_design_team" if m[:2] in ("ES", "IS", "TS") else "natural_meeting", m[:6], ["words_joined_per_act", "ordered_by_time", "act_mapped_to_professional_act_by_rule", "later_act_of_adjacency_pair_is_reply"]))
    write_jsonl(cdir("D06") / "ami_meetings.jsonl.gz", rows); return dict(meetings=len(rows), acts=sum(len(r["acts"]) for r in rows), dropped=dict(drop), pair_order=dict(late), by_split=dict(Counter(r["provenance"]["split"] for r in rows)))


ICSI_PRO = [("arp", "partial_rejection"), ("aap", "partial_acceptance"), ("ar", "rejection"), ("aa", "acceptance"), ("cc", "commitment"), ("co", "command"), ("cs", "proposal"), ("bu", "understanding_check"), ("br", "repetition_request"), ("am", "non_committal")]
def icsi():
    z = zipfile.ZipFile(RAW / "icsi/ICSI_core_NXT.zip"); F = defaultdict(list); rows, drop = [], Counter()
    for n in sorted(z.namelist()):
        if n.endswith(".dialogue-acts.xml"): F[Path(n).name.split(".")[0]].append(n)
    part = lambda m: {"Bro": "dev", "Bed": "test"}.get(m[:3], "train"); P = defaultdict(set); X = {}
    for m, fs in F.items():
        L = []
        for n in fs:
            wn = n.replace("DialogueActs", "Words").replace("dialogue-acts", "words"); W = words(z, wn); pos = {w[0]: k for k, w in enumerate(W)}
            for d in ET.fromstring(z.read(n)):
                try: t = span(W, pos, d)
                except KeyError: drop["word_reference_missing"] += 1; continue
                if not t: drop["no_words"] += 1; continue
                ty = d.get("type")
                if not ty: drop["untyped"] += 1; continue
                tg = set(re.split(r"[\^|:.]", ty)); P[part(m)].add(d.get("participant"))
                L.append((float(d.get("starttime") or 0), n.split(".")[1], d.get("participant"), ty, next((b for a, b in ICSI_PRO if a in tg), None), t))
        X[m] = sorted(L, key=lambda x: (x[0], x[1]))
    tr = P["train"]
    for m, L in X.items():
        acts = [dict(i=k, speaker=a, role=None, person_id=hid("person", "icsi", p), start=s, act=ty, professional_act=pro, text=t, reply_to=None, reply_type=None, speaker_in_train=part(m) != "train" and p in tr) for k, (s, a, p, ty, pro, t) in enumerate(L)]
        rows.append(meeting("icsi", m, part(m), acts, "natural_research_meeting", m[:3], ["words_joined_per_act", "ordered_by_time", "act_mapped_to_professional_act_by_rule", "split_by_meeting_series"]))
    write_jsonl(cdir("D06") / "icsi_meetings.jsonl.gz", rows)
    return dict(meetings=len(rows), acts=sum(len(r["acts"]) for r in rows), dropped=dict(drop), speakers={k: len(v) for k, v in P.items()}, speakers_shared=dict(train_dev=len(tr & P["dev"]), train_test=len(tr & P["test"]), dev_test=len(P["dev"] & P["test"])), acts_by_shared_speakers=sum(a["speaker_in_train"] for r in rows for a in r["acts"]), by_split=dict(Counter(r["provenance"]["split"] for r in rows)))


def hacked():
    R = list(csv.DictReader(open(RAW / "hacked/HACKED_Hackathon1Sample.tab", encoding="utf-8-sig"), delimiter="\t")); cd = lambda t: [x.strip() for x in t.split(",") if x.strip()]; acts = []
    for k, r in enumerate(R):
        h, m, s = map(int, r["Time"].split(":")); acts.append(dict(i=k, speaker=r["Speaker"].replace("Spealer", "Speaker"), role=None, person_id=None, start=float(h * 3600 + m * 60 + s), act=None, professional_act=None, text=r["Speech Segment"], reply_to=None, reply_type=None, open_codes=cd(r["Open code(s)"]), themes=cd(r["Axial code(s)"])))
    write_jsonl(cdir("D06") / "hacked_hackathon.jsonl.gz", [meeting("hacked", "Hackathon1Sample", "dev", acts, "real_hackathon_team", "hackathon1", ["speaker_typo_fixed", "codes_split"], "human_qualitative_coding")])
    return dict(segments=len(acts), coded=sum(bool(a["themes"]) for a in acts), themes=dict(Counter(t for a in acts for t in a["themes"]).most_common(15)))


def linking():
    """ESCO skill-linking sets. Sentences come from SkillSpan (house, tech) and TechWolf. Published for evaluation, so never training."""
    lab = {}
    for s in read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz"):
        for a in s["alt_labels"]: lab.setdefault(norm(a), s["skill_id"])
    lab |= {norm(s["label"]): s["skill_id"] for s in read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz")}
    rows, st = [], Counter()
    for n in ("house", "tech", "techwolf"):
        rd = lambda f: list(csv.DictReader(open(RAW / f"esco_linking_{n}/{f}.csv", encoding="utf-8"))) if (RAW / f"esco_linking_{n}/{f}.csv").exists() else []
        T = {norm(r["sentence"]) for r in rd("test")}
        for f, sp in (("validation", "dev"), ("test", "test")):
            for k, r in enumerate(rd(f)):
                l = r["label"]; sid = lab.get(norm(l)); state = {"LABEL NOT PRESENT": "no_esco_skill", "UNDERSPECIFIED": "underspecified"}.get(l, "linked"); assert sid or state != "linked"
                dup = sp == "dev" and norm(r["sentence"]) in T; st[f"{n}:{sp}:{state}"] += 1
                rows.append(dict(record_id=hid("link", n, f, k), collection="D01", task="skill_linking", language="en", subset=n, sentence=r["sentence"], span=r.get("span") or None, link_status=state, skill_id=sid if state == "linked" else None, skill_label=l if state == "linked" else None,
                    provenance=provenance(f"esco_linking_{n}", f"{f}:{k}", sp, origin="real_human_data", annotation="human_skill_linking", status="official_partition", transformations=["esco_label_to_id"], exclusion_reason="sentence_also_in_test" if dup else None)))
    write_jsonl(cdir("D01") / "esco_skill_linking.jsonl", rows); return dict(st)


def sotopia():
    G = {}
    for l in open(RAW / "sotopia_dataset/sotopia_episodes_v1.jsonl", encoding="utf-8"):
        e = json.loads(l); g = G.setdefault(e["environment_id"], dict(environment_id=e["environment_id"], codename=e["codename"], scenario=e["scenario"], private_goals=[re.sub(r"<[^>]+>", "", v) for v in e["social_goals"].values()], episodes=0, license="CC-BY-SA-4.0", use="design reference only")); g["episodes"] += 1
    write_jsonl(REFERENCE / "sotopia/scenarios.jsonl", [G[k] for k in sorted(G)]); return dict(scenarios=len(G), episodes=sum(g["episodes"] for g in G.values()))


def saudilang():
    R = list(csv.DictReader(open(RAW / "saudilang_cs/scc_testset.csv", encoding="utf-8-sig"))); la = re.compile("[A-Za-z]")
    write_jsonl(RESTRICTED / "unresolved/saudilang_cs.jsonl.gz", [dict(record_id=hid("scc", r["Segment_ID"]), language="ar-SA", episode=hid("ep", r["Link"]), speaker=r["Speaker"], start=float(r["SegmentStart"]), text=r["Original_text"], code_switched=bool(la.search(r["Original_text"])),
        provenance=provenance("saudilang_cs", r["Segment_ID"], "unassigned", origin="real_human_data", annotation="human_transcription", status="blocked_license_conflict", exclusion_reason="license_conflict")) for r in R])
    return dict(segments=len(R), code_switched=sum(bool(la.search(r["Original_text"])) for r in R), episodes=len({r["Link"] for r in R}), speakers=4)


JOBS = dict(talentclef=(talentclef, ["talentclef2026", "talentclef2025"]), onet=(onet, ["onet"]), esco_arabic=(esco_ar, ["esco_arabic_api"]), ami=(ami, ["ami"]), icsi=(icsi, ["icsi"]), hacked=(hacked, ["hacked"]), linking=(linking, ["esco_linking_house", "esco_linking_tech", "esco_linking_techwolf"]), sotopia=(sotopia, ["sotopia_dataset"]), saudilang=(saudilang, ["saudilang_cs"]))


def run(n):
    f, need = JOBS[n]; miss = [x for x in need if not (RAW / x).exists()]
    return n, dict(skipped=f"raw files absent: {miss}") if miss else f()


def main():
    with ProcessPoolExecutor(4) as ex: out = dict(ex.map(run, JOBS))
    write_json(REPORTS / "prep_external.json", out); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()

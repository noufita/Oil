"""D01 fictional profiles, D05 owner mandates, D02 opportunities. People and opportunities are split before any pairing."""
import datetime, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import *

N_ANCHOR = {"train": 80, "dev": 32, "test": 32}
N_JOB = {"train": 40, "dev": 14, "test": 14}
N_HACK = {"train": 24, "dev": 8, "test": 8}
DAY0 = datetime.date(2027, 1, 3)


def cap(t):
    return t[0].upper() + t[1:]


def ev_strength(skill, evs):
    st = skill["evidence_status"]
    return {"verified": 0.9, "unsupported": 0.1, "inferred": 0.4}.get(st, 0.6 if skill["evidence_ids"] else 0.3)


def build_profile(split, i, arch, r, lineage=None, base=None, mutate=None):
    lab, occ = esco_index(), OCC
    pid = hid("profile", split, i, mutate or "anchor"); lineage = lineage or pid
    occ_label, role, core, wide = ARCH[arch]
    if base:
        p = json.loads(json.dumps(base)); p["profile_id"] = pid
    else:
        yrs = r.choice([0, 1, 1, 2, 3, 4, 5, 7, 9, 12])
        chosen = r.sample(core, r.randint(4, 6)) + r.sample(wide, r.randint(1, 3))
        p = dict(profile_id=pid, city=r.choice(CITY), years_experience=yrs, languages=r.choice([["ar", "en"], ["ar", "en"], ["ar"], ["en"], ["ar", "en", "fr"]]),
                 skills=[dict(skill_id=lab[l], label=l, listed_by_owner=True, claimed_years=min(yrs, r.randint(0, max(1, yrs))), evidence_status="self_reported", evidence_ids=[]) for l in chosen], evidence=[], projects=[])
        for k in range(r.randint(1, 3)):
            sub = r.sample(p["skills"], min(len(p["skills"]), r.randint(1, 3))); th = r.choice(THEME)
            kind = r.choice(["project_link", "project_link", "certificate", "employer_reference"])
            eid = hid("ev", pid, k); checked = kind != "project_link" and r.random() < 0.7
            p["evidence"].append(dict(evidence_id=eid, type=kind, is_fictional=True, issuer_checked=checked, supports=[s["skill_id"] for s in sub], topic=th[0]))
            if kind == "project_link":
                p["projects"].append(dict(title=th[0].title(), summary=f"Worked on a prototype to {th[1]}.", skill_ids=[s["skill_id"] for s in sub], evidence_id=eid))
            for s in sub:
                s["evidence_ids"].append(eid)
                if checked: s["evidence_status"] = "verified"
        # A project artefact can imply a skill the owner never listed.
        rest = [l for l in core if l not in chosen]
        if p["projects"] and rest and r.random() < 0.5:
            l = r.choice(rest); pj = p["projects"][0]; pj["skill_ids"].append(lab[l])
            p["skills"].append(dict(skill_id=lab[l], label=l, listed_by_owner=False, claimed_years=None, evidence_status="inferred", evidence_ids=[pj["evidence_id"]]))
        if r.random() < 0.25:  # claim contradicted by the profile itself
            c = [s for s in p["skills"] if s["evidence_status"] == "self_reported" and not s["evidence_ids"]]
            if c:
                s = r.choice(c); s["claimed_years"] = yrs + r.randint(3, 6); s["evidence_status"] = "unsupported"
    if mutate == "missing_must_have":
        p["skills"] = [s for s in p["skills"] if s["skill_id"] != base["_key"]]
    if mutate == "unsupported_claim":
        for s in p["skills"]:
            if s["skill_id"] == base["_key"]:
                s.update(evidence_status="unsupported", evidence_ids=[], claimed_years=p["years_experience"] + 4)
    if mutate:
        for e in p["evidence"]: e["supports"] = [x for x in e["supports"] if x != base["_key"]]
        for j in p["projects"]: j["skill_ids"] = [x for x in j["skill_ids"] if x != base["_key"]]
    p.pop("_key", None)
    for s in p["skills"]: s["evidence_strength"] = ev_strength(s, p["evidence"])
    p.update(name=f"{r.choice(FIRST)} {r.choice(LAST)}", archetype=arch, occupation_id=occ[occ_label], occupation=occ_label, team_role=role, lineage_id=lineage, variant=mutate or "anchor")
    p["agent_id"] = "agent_" + pid[8:]; p["owner_mandate_id"] = "mandate_" + pid[8:]
    return p


def render_cv(p, r):
    """CV text plus character offsets of every listed skill mention (exact by construction)."""
    lab = {s["skill_id"]: surface(s["label"]) for s in p["skills"]}
    parts, ments = [], []
    def add(t): parts.append(t)
    def sk(sid):
        st = sum(map(len, parts)); parts.append(lab[sid]); ments.append(dict(start=st, end=st + len(lab[sid]), skill_id=sid))
    def seq(ids, sep=", "):
        for k, i in enumerate(ids):
            if k: add(sep)
            sk(i)
    listed = [s["skill_id"] for s in p["skills"] if s["listed_by_owner"]]; y = p["years_experience"]
    exp = "Recent graduate, no paid experience yet" if y == 0 else f"{y} year{'s' * (y > 1)} of professional experience"
    style = r.randrange(4)
    claims = [s for s in p["skills"] if s["evidence_status"] == "unsupported"]
    if style == 0:
        add(f"{p['name']}\n{cap(p['occupation'])} | {p['city']}\n\nSUMMARY\n{exp}.\n\nSKILLS\n- "); seq(listed, "\n- ")
        if p["projects"]:
            add("\n\nPROJECTS")
            for j in p["projects"]: add(f"\n{j['title']}: {j['summary']}")
    elif style == 1:
        add(f"I am {p['name']}, based in {p['city']}. {exp}, mostly as a {p['occupation']}. Day to day I rely on "); seq(listed[:3]); add(".")
        if listed[3:]: add(" I have also worked with "); seq(listed[3:]); add(".")
        for j in p["projects"]: add(f" One project I can show is about {j['title'].lower()}. {j['summary']}")
    elif style == 2:
        add(f"Name: {p['name']}\nCity: {p['city']}\nTarget role: {p['occupation']}\nExperience: {y} years\nLanguages: {', '.join(p['languages'])}\nKey skills: "); seq(listed, "; ")
        for j in p["projects"]: add(f"\nProject: {j['title']} ({j['summary'].rstrip('.')})")
    else:
        add(f"{cap(p['occupation'])} in {p['city']}. "); half = max(1, len(listed) // 2); seq(listed[:half]); add(f".\n{exp}.\n")
        for j in p["projects"]: add(f"* {j['title']}: {j['summary']}\n")
        if listed[half:]: add("Also comfortable with: "); seq(listed[half:]); add(".")
        add(f"\n{p['name']}")
    for s in claims: add(f"\nNote: {s['claimed_years']} years of "); sk(s["skill_id"]); add(".")
    for e in p["evidence"]:
        if e["type"] != "project_link": add(f"\n{e['type'].replace('_', ' ').capitalize()} available on request ({e['topic']}).")
    return "".join(parts), ments


def build_mandate(p, r, split):
    goals = r.sample(list(GOALS), 2); roles = sorted({a[1] for a in ARCH.values()})
    adj = [x for x in roles if x != p["team_role"]]
    pref = [p["team_role"]] + (r.sample(adj, 1) if r.random() < 0.4 else [])
    unwanted = r.sample([x for x in adj if x not in pref], r.randint(1, 3))
    if "career_change" in goals and r.random() < 0.5:
        unwanted = [p["team_role"]] + unwanted[:1]; pref = [x for x in pref if x != p["team_role"]] or [r.choice([x for x in adj if x not in unwanted])]
    slots = sorted(r.sample(SLOTS, r.randint(3, 6)), key=SLOTS.index)
    return dict(owner_mandate_id=p["owner_mandate_id"], profile_id=p["profile_id"], agent_id=p["agent_id"], goals=goals, interests=r.sample([t[0] for t in THEME], 2),
        preferred_roles=pref, unwanted_roles=unwanted, availability=dict(slots=slots, max_weekly_hours=r.choice([6, 8, 10, 12, 16, 20])),
        constraints=dict(min_hourly_pay_sar=r.choice([None, 60, 80, 100, 130, 160]) if "earn_income" not in goals else r.choice([80, 100, 130, 160]),
                         excluded_organisations=r.sample(ORG, r.choice([0, 0, 1])), remote_only=r.random() < 0.25),
        information_sharing={"skills_summary": "public", "project_links": r.choice(["public", "public", "ask_owner"]), "availability_slots": r.choice(["public", "ask_owner"]),
                             "minimum_pay": "never", "current_employer": r.choice(["never", "ask_owner"]), "health_accommodation": "never", "phone_number": "ask_owner"},
        authority=dict(may_accept=["information_meeting"] + (["hackathon_team"] if r.random() < 0.7 else []), requires_owner_approval=[], max_weekly_hours_without_approval=r.choice([6, 8, 10])))


def finish_mandate(m):
    kinds = ["information_meeting", "hackathon_team", "part_time_contract", "full_time_contract"]
    m["authority"]["requires_owner_approval"] = [k for k in kinds if k not in m["authority"]["may_accept"]]
    return m


def mandate_for(p, split):
    return finish_mandate(build_mandate(p, rng("mandate", p["profile_id"]), split))


def build_opportunity(split, i, kind, r, anchors):
    lab = esco_index(); a = r.choice(anchors); arch = a["archetype"]; _, role, core, wide = ARCH[arch]
    oid = hid("opp", "pmad", split, kind, i); org = r.choice(ORG); th = r.choice(THEME)
    names = {s["skill_id"]: s["label"] for s in a["skills"]}
    good = [s["skill_id"] for s in a["skills"] if s["evidence_strength"] >= 0.3]
    core_ids = [x for x in good if names[x] in core] or good
    req = r.sample(core_ids, min(len(core_ids), r.randint(2, 3)))
    pool = [lab[l] for l in core + wide if lab[l] not in req]; pref = r.sample(pool, r.randint(1, 3))
    inv = {v: k for k, v in lab.items()}
    dl = DAY0 + datetime.timedelta(days=r.randint(5, 40))
    o = dict(opportunity_id=oid, opportunity_type=kind, organisation=org, objective=th[1], theme=th[0], anchor_profile_id=a["profile_id"],
        required_skills=[dict(skill_id=x, label=inv[x]) for x in req], preferred_skills=[dict(skill_id=x, label=inv[x]) for x in pref],
        min_years_experience=r.choice([y for y in (0, 0, 1, 2, 3, 5) if y <= max(a["years_experience"], 1)]) if kind == "job" else None, required_languages=r.choice([[l] for l in a["languages"] if l != "fr"] + [["ar", "en"]]),
        weekly_hours=r.choice([4, 6, 8, 10, 12]) if kind != "job" else r.choice([h for h in (6, 8, 10, 12, 16, 20) if h <= mandate_for(a, split)["availability"]["max_weekly_hours"]] * 2 + [20, 40]), slots=sorted(r.sample(SLOTS, 2), key=SLOTS.index) if kind != "job" else None,
        hourly_pay_sar=r.choice([70, 90, 120, 150, 180]) if kind == "job" else None, location=r.choice(["remote", *CITY]), application_deadline=dl.isoformat())
    if kind == "job": o["roles"] = [role]; o["title"] = cap(ARCH[arch][0])
    else:
        others = r.sample([x[1] for k, x in ARCH.items() if k != arch], r.randint(2, 3)); o["roles"] = [role] + others; o["title"] = f"{th[0].title()} Hackathon"
        o["team_size"] = dict(min=len(o["roles"]), max=len(o["roles"]) + 1)
    miss, contra = [], []
    if r.random() < 0.25:
        f = r.choice(["weekly_hours", "application_deadline", "hourly_pay_sar"] if kind == "job" else ["weekly_hours", "application_deadline"]); o[f] = None; miss.append(f)
    if kind == "job" and r.random() < 0.15:
        lo = o["min_years_experience"]; contra.append(dict(field="min_years_experience", values=[lo, lo + 3])); o["min_years_experience"] = None
    o["missing_fields"], o["contradictions"] = miss, contra
    return o


def render_opportunity(o, r):
    j = lambda xs: ", ".join(surface(s["label"]) for s in xs); role = lambda x: x.replace("_", " ")
    L = {"ar": "Arabic", "en": "English"}; T = []
    c = {x["field"]: x["values"] for x in o["contradictions"]}
    yrs = c.get("min_years_experience")
    if o["opportunity_type"] == "job":
        T.append(r.choice([f"{o['organisation']} is hiring: {o['title'] if o['title'][:3] == 'ICT' else o['title'].lower()}.", f"{o['title']} wanted at {o['organisation']}.", f"Role: {o['title']}\nEmployer: {o['organisation']}"]))
        T.append(r.choice([f"The aim of the role is to {o['objective']}.", f"You will help us {o['objective']}."]))
        T.append(r.choice([f"You must have: {j(o['required_skills'])}.", f"Essential: {j(o['required_skills'])}.", f"We cannot consider applicants without {j(o['required_skills'])}."]))
        T.append(r.choice([f"Nice to have: {j(o['preferred_skills'])}.", f"A plus: {j(o['preferred_skills'])}."]))
        if yrs: T.append(f"At least {yrs[0]} years of experience."); 
        elif o["min_years_experience"]: T.append(f"Minimum experience: {o['min_years_experience']} year{'s' * (o['min_years_experience'] > 1)}.")
        else: T.append("Open to people with no prior experience.")
        T.append(f"Workload: {o['weekly_hours']} hours a week." if o["weekly_hours"] else "Workload to be agreed.")
        T.append(f"Pay: {o['hourly_pay_sar']} SAR per hour." if o["hourly_pay_sar"] else "Pay will be discussed later.")
        if yrs: T.append(f"Applicants with fewer than {yrs[1]} years of experience will not be shortlisted.")
    else:
        T.append(r.choice([f"{o['title']}, hosted by {o['organisation']}.", f"Join the {o['title']} by {o['organisation']}."]))
        T.append(f"Challenge: {o['objective']}.")
        T.append(f"Teams of {o['team_size']['min']} to {o['team_size']['max']} covering: {', '.join(map(role, o['roles']))}.")
        T.append(f"Every team needs someone with {j(o['required_skills'])}."); T.append(f"Helpful extras: {j(o['preferred_skills'])}.")
        T.append(f"Expect about {o['weekly_hours']} hours of work each week" + "." if o["weekly_hours"] else "The time commitment will be announced.")
        T.append("Mandatory sessions: " + " and ".join(s.replace("_eve", " evening").replace("_day", " daytime").capitalize() for s in o["slots"]) + ".")
    T.append(f"Working language: {' and '.join(L[x] for x in o['required_languages'])}.")
    T.append("Remote." if o["location"] == "remote" else f"On site in {o['location']}.")
    T.append(f"Apply by {o['application_deadline']}." if o["application_deadline"] else "Closing date to be confirmed.")
    return r.choice([" ", "\n"]).join(T)


OCC = occupation_ids()


def generate():
    W = {"profiles": {}, "mandates": {}, "opps": {}, "split": {}}
    archs = list(ARCH); R1, R2, R5 = [], [], []
    for sp in ("train", "dev", "test"):
        prof = []
        for i in range(N_ANCHOR[sp]):
            r = rng("profile", sp, i); a = build_profile(sp, i, archs[i % len(archs)], r); prof.append(a)
        opps = [build_opportunity(sp, i, k, rng("opp", sp, k, i), prof) for k, n in (("job", N_JOB[sp]), ("hackathon", N_HACK[sp])) for i in range(n)]
        # Hard negatives: the anchor edited on exactly one must-have skill. Shares lineage with the anchor, so the same split.
        done = set()
        for o in [x for x in opps if x["opportunity_type"] == "job"]:
            b = next(p for p in prof if p["profile_id"] == o["anchor_profile_id"]); key = o["required_skills"][0]["skill_id"]
            for mut in ("missing_must_have", "unsupported_claim"):
                if (b["profile_id"], mut) in done: continue
                done.add((b["profile_id"], mut)); r = rng("twin", b["profile_id"], mut)
                prof.append(build_profile(sp, b["profile_id"], b["archetype"], r, lineage=b["lineage_id"], base=dict(b, _key=key), mutate=mut))
        for p in prof:
            r = rng("render", p["profile_id"]); m = mandate_for(p, sp); cv, ments = render_cv(p, r)
            W["profiles"][p["profile_id"]] = p; W["mandates"][p["profile_id"]] = m; W["split"][p["profile_id"]] = sp
            for x in ments: assert cv[x["start"]:x["end"]]
            R1.append(dict(record_id=hid("prof", p["profile_id"]), collection="D01", task="professional_profile", language="en", **p, cv_text=cv, skill_mentions=ments, is_fictional=True,
                           provenance=custom_prov(p["profile_id"], sp, tf=["split_before_pairing", "esco_grounded_skills"] + (["counterfactual_edit"] if p["variant"] != "anchor" else []))))
            R5.append(dict(record_id=hid("mand", p["profile_id"]), collection="D05", task="owner_mandate", language="en", **m, is_fictional=True, provenance=custom_prov(m["owner_mandate_id"], sp)))
        for o in opps:
            t = render_opportunity(o, rng("orender", o["opportunity_id"])); W["opps"][o["opportunity_id"]] = o; W["split"][o["opportunity_id"]] = sp
            lab = {k: v for k, v in o.items() if k not in ("opportunity_id", "anchor_profile_id", "theme")}
            lab["required_skills"] = [surface(s["label"]) for s in o["required_skills"]]; lab["preferred_skills"] = [surface(s["label"]) for s in o["preferred_skills"]]
            R2.append(dict(record_id=hid("oppx", o["opportunity_id"]), collection="D02", task="opportunity_extraction", language="en", opportunity_id=o["opportunity_id"], opportunity_type=o["opportunity_type"],
                           text=t, labels=lab, required_skill_ids=[s["skill_id"] for s in o["required_skills"]], preferred_skill_ids=[s["skill_id"] for s in o["preferred_skills"]], is_fictional=True,
                           provenance=custom_prov(o["opportunity_id"], sp, annotation="labels_by_construction", tf=["text_rendered_from_structure"])))
    write_jsonl(cdir("D01") / "custom_profiles.jsonl", R1); write_jsonl(cdir("D02") / "custom_opportunities.jsonl", R2); write_jsonl(cdir("D05") / "owner_mandates.jsonl", R5)
    write_json(INTERIM / "custom_world.json", W)
    return W


if __name__ == "__main__":
    W = generate(); from collections import Counter
    print("profiles", Counter(W["split"][p] for p in W["profiles"]), "opps", Counter(W["split"][o] for o in W["opps"]))

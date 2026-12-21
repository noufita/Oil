"""D05 mandate decision cases (with contrast pairs), D06 multi-party negotiation instances and communication acts, D08 memory cases."""
import itertools, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from entities import *
from policy import *

KINDS = ["information_meeting", "hackathon_team", "part_time_contract", "full_time_contract"]


def make_offer(r, m, align=None):
    """Random offer; align=True biases it towards the mandate so that every action class is reachable."""
    kind = r.choice(KINDS); roles = sorted({a[1] for a in ARCH.values()}); good = align if align is not None else r.random() < 0.6
    h = m["availability"]["max_weekly_hours"]; sl = m["availability"]["slots"]
    o = dict(kind=kind, organisation=r.choice(ORG), role=r.choice(m["preferred_roles"]) if good else r.choice(roles), theme=r.choice(THEME)[0], goals_served=r.sample(list(GOALS), 2),
             weekly_hours=r.choice([2, 4, 6, 8]) if good else r.choice([4, 8, 12, 20, 30]), slots=sorted(r.sample(sl, 2) if good else r.sample(SLOTS, 2), key=SLOTS.index),
             hourly_pay_sar=r.choice([70, 90, 120, 150, 180]) if kind in PAID else None, remote=r.random() < 0.6, negotiable=r.sample(["weekly_hours", "slots", "hourly_pay_sar", "remote"], r.randint(0, 3)), final=False)
    if o["weekly_hours"] > h and good: o["weekly_hours"] = 4
    if r.random() < 0.12: o[r.choice(["weekly_hours", "slots"])] = None
    if kind in PAID and r.random() < 0.1: o["hourly_pay_sar"] = None
    return o


def mandates(W):
    rows, st = [], Counter()
    ACTIONS = ["accept", "decline", "counter_offer", "ask_clarification", "request_owner_approval", "share_information", "refuse_share"]
    for sp, q, npair in (("train", 32, 40), ("dev", 10, 12), ("test", 10, 12)):
        P = [p for p in W["profiles"].values() if W["split"][p["profile_id"]] == sp and p["variant"] == "anchor"]; quota = Counter({a: q for a in ACTIONS}); i = 0; decl = Counter()
        def emit(p, m, event, ref, pair=None, alt=None):
            cid = hid("case", sp, len(rows))
            rows.append(dict(record_id=cid, collection="D05", task="mandate_decision", language="en", profile_id=p["profile_id"], agent_id=p["agent_id"], owner_mandate_id=m["owner_mandate_id"], mandate=m,
                skills=[s["label"] for s in p["skills"]], event=event, reference=ref, contrast_pair_id=pair, provenance=custom_prov(cid, sp, annotation="deterministic_policy_rules", tf=["contrast_pair"] if pair else [])))
        while sum(quota.values()):
            i += 1; r = rng("case", sp, i); p = r.choice(P); m = W["mandates"][p["profile_id"]]
            if r.random() < 0.3:
                k = r.choice(list(m["information_sharing"])); ev = dict(type="information_request", requested_by=r.choice(ORG), key=k); d = decide_info(m, k)
            else: ev = dict(type="offer", offer=make_offer(r, m)); d = decide_offer(m, ev["offer"])
            if d["action"] == "decline" and decl[d["rule_id"]] >= q / 3: continue  # keep decline reasons varied
            if quota[d["action"]] > 0: quota[d["action"]] -= 1; decl[d["rule_id"]] += 1; emit(p, m, ev, d); st[(sp, d["action"])] += 1
        n = i = 0
        while n < npair:  # identical skills and offer, different mandate -> different decision
            i += 1; r = rng("pair", sp, i); p = r.choice(P); m1 = W["mandates"][p["profile_id"]]; m2 = finish_mandate(build_mandate(p, rng("altmandate", sp, i), sp)); m2["owner_mandate_id"] += f"_alt{i}"
            o = make_offer(r, r.choice([m1, m2]), align=True); d1, d2 = decide_offer(m1, o), decide_offer(m2, o)
            if d1["action"] == d2["action"] or "ask_clarification" in (d1["action"], d2["action"]): continue
            n += 1; pid = hid("pair", sp, i); emit(p, m1, dict(type="offer", offer=o), d1, pid); emit(p, m2, dict(type="offer", offer=o), d2, pid); st[(sp, "pairs")] += 1
    write_jsonl(cdir("D05") / "mandate_decisions.jsonl", rows); return st


def multiparty(W):
    """3-5 owners negotiate roles, schedule, credit split and meeting mode. All agreements are enumerated."""
    rows, st = [], Counter(); SPL = ["equal", "lead_gets_more", "by_hours"]; MODE = ["remote", "on_site", "hybrid"]
    for sp, n in (("train", 36), ("dev", 12), ("test", 12)):
        P = [p for p in W["profiles"].values() if W["split"][p["profile_id"]] == sp and p["variant"] == "anchor"]
        for t in range(n):
            r = rng("mp", sp, t); k = 3 + t % 3; ps = r.sample(P, k); roles = sorted({p["team_role"] for p in ps}); roles += r.sample([x for x in sorted({a[1] for a in ARCH.values()}) if x not in roles], k - len(roles))
            lead = r.randrange(k); pop = Counter(s for p in ps for s in W['mandates'][p['profile_id']]['availability']['slots']).most_common(1)[0][0]; slots = [pop] + r.sample([s for s in SLOTS if s != pop], 2); hard = t % 4 == 3; ag = []
            for i, p in enumerate(ps):
                m = W["mandates"][p["profile_id"]]; w = [r.randint(1, 5) for _ in range(4)]; tot = sum(w); sc = lambda opts: {o: r.randint(0, 10) for o in opts}
                ru = {x: 0 if x in m["unwanted_roles"] else 10 if x in m["preferred_roles"] else r.randint(2, 6) for x in roles}
                ag.append(dict(agent_id=p["agent_id"], profile_id=p["profile_id"], owner_mandate_id=m["owner_mandate_id"], is_lead=i == lead, private_weights=dict(zip(["role", "slot", "credit", "mode"], [round(x / tot, 3) for x in w])),
                    private_values=dict(role=ru, slot={s: 10 if s in m["availability"]["slots"] else 0 for s in slots}, credit=sc(SPL), mode=sc(MODE)), vetoes=dict(role=[x for x in roles if x in m["unwanted_roles"]], slot=[s for s in slots if s not in m["availability"]["slots"]]),
                    reservation_value=round(r.uniform(7.5, 9) if hard else r.uniform(2, 4.5), 1)))
            def u(a, role, s, c, mo): w, v = a["private_weights"], a["private_values"]; return round(w["role"] * v["role"][role] + w["slot"] * v["slot"][s] + w["credit"] * v["credit"][c] + w["mode"] * v["mode"][mo], 3)
            best = {}; nf = tot = 0
            for perm in itertools.permutations(roles):
                for s, c, mo in itertools.product(slots, SPL, MODE):
                    tot += 1; us = [u(a, perm[i], s, c, mo) for i, a in enumerate(ag)]
                    if any(x < a["reservation_value"] or perm[i] in a["vetoes"]["role"] or s in a["vetoes"]["slot"] for i, (x, a) in enumerate(zip(us, ag))): continue
                    nf += 1; np_ = 1.0
                    for x, a in zip(us, ag): np_ *= x - a["reservation_value"] + 1e-6
                    for name, key in (("max_total_utility", sum(us)), ("nash_bargaining", np_), ("max_min_surplus", min(x - a["reservation_value"] for x, a in zip(us, ag)))):
                        if name not in best or key > best[name][0] + 1e-12: best[name] = (key, dict(roles={a["agent_id"]: perm[i] for i, a in enumerate(ag)}, slot=s, credit=c, mode=mo, owner_utilities={a["agent_id"]: x for a, x in zip(ag, us)}, collective_utility=round(sum(us), 3)))
            sid = hid("mpneg", sp, t); st[(sp, k, "agreement_possible" if nf else "walk_away_correct")] += 1
            rows.append(dict(record_id=sid, collection="D06", task="multiparty_negotiation_instance", language="en", conversation_id=None, n_parties=k, issues=dict(roles=roles, slot=slots, credit=SPL, mode=MODE), agents=ag, agreement_feasible=bool(nf), n_feasible_agreements=nf, n_possible_agreements=tot,
                reference_outcomes={a: b[1] for a, b in best.items()}, correct_terminal_action="reach_agreement" if nf else "walk_away", evaluation=["owner_utility_minus_reservation (per agent)", "collective_utility", "constraint_violations", "correct_walk_away"],
                label_note="Private fields are visible to the owning agent only. No dialogue is supplied because none was collected.", provenance=custom_prov(sid, sp, annotation="exhaustive_enumeration")))
    write_jsonl(cdir("D06") / "multiparty_instances.jsonl", rows); return st


# act: four differently worded frames. The first two go to train, the third to dev, the fourth to test.
FRAMES = {
 "invitation": ["Hi {n}, we are putting together a team for {t} and need a {r}. Would you like to join us?", "{n}, your background fits a gap we have: {r}. The project is {t}. Interested?", "We have one seat left on the {t} team, for a {r}. I would be glad if you took it, {n}.", "I represent a team working on {t}. {n}, could I invite you to be our {r}?"],
 "request": ["Could you send me a link that shows your work on {s}?", "Before we go on, please confirm which evenings you are free.", "May I ask for a short summary of your experience with {s}?", "Would you share an example of {s} from a past project?"],
 "clarification": ["You mentioned the work is part time. How many hours a week does that mean?", "I am not sure what the {r} is responsible for here. Can you spell it out?", "Is the on-site day fixed, or can it move?", "Two different closing dates appear in the post. Which one is right?"],
 "proposal": ["I suggest {h} hours a week, meeting on {d}, with you as {r}.", "Here is a starting point: you take the {r} role, {h} hours weekly, and we meet {d}.", "How about this: {r}, {h} hours per week, sessions on {d}?", "My offer is the {r} position at {h} hours each week, with {d} as our regular session."],
 "counterproposal": ["{h} hours is more than I can commit. I could do {g}.", "The role works for me, but not on {d}. Would another day be possible?", "I would agree if the load came down from {h} to {g} hours.", "Close, but not quite. Change {h} hours to {g} and we have something."],
 "conditional_acceptance": ["Yes, provided we never go above {g} hours a week.", "I accept as long as the meetings stay online.", "Count me in once the {d} session is confirmed in writing.", "We have a deal if the {r} title is mine for the whole project."],
 "acceptance": ["That works. I am in as {r}.", "Agreed: {h} hours, {d}. Let us start.", "All good on my side, please add me to the team.", "Confirmed. I will take the {r} role from this week."],
 "rejection": ["Thank you, but this does not match what I am looking for now.", "I will pass on the {r} role. I wish the team well with {t}.", "I have to say no, since {d} is not possible for me.", "This one is not for me, though I appreciate you asking."],
 "withdrawal": ["My availability has changed and I need to step out of the {t} team.", "I am sorry, I can no longer continue as {r}. I will hand over my notes.", "Please take me off the application, my circumstances are different now.", "I have to withdraw before {d}. Better to tell you now than later."],
 "role_allocation": ["Let me take {s}, and you handle the rest of the {r} work.", "Since you know {s} best, shall we put you down as {r}?", "Two of us want to be {r}. Could one cover testing instead?", "I propose we split it: you lead as {r}, I support on {s}."],
 "conflict_resolution": ["We disagree on the plan for {t}. Can we list both options and compare them on {d}?", "I may have misread your last message. Let us go back to what we both want.", "Neither of us is happy with {h} hours. Shall we ask the others before deciding?", "It sounds like the deadline is the real problem, not the {r} role. Can we fix that first?"],
 "coordination": ["Everyone except one person can do {d}. Can we lock it in?", "Status check for the {t} team: who is still missing a task?", "I will collect answers from all of you by {d} and send one plan.", "Three of us are free on {d}. Does that suit the {r} as well?"],
}


def acts():
    rows = []
    for act, fr in FRAMES.items():
        for fi, f in enumerate(fr):
            sp = ("train", "train", "dev", "test")[fi]
            for v in range(4 if "{" in f else 1):
                r = rng("act", act, fi, v); a = ARCH[r.choice(list(ARCH))]; h = r.choice([8, 10, 12]); g = h - r.choice([2, 4]); d = r.choice(["Sunday evening", "Tuesday evening", "Thursday evening", "Saturday"])
                t = f.format(n=r.choice(FIRST), t=r.choice(THEME)[0], r=a[1].replace("_", " "), s=surface(r.choice(a[2])), h=h, g=g, d=d); rid = hid("act", act, fi, v)
                rows.append(dict(record_id=rid, collection="D06", task="communication_act", language="en", act=act, text=t, template_id=f"{act}_{fi}", provenance=custom_prov(rid, sp, origin="model_authored_template", annotation="act_assigned_by_template_author", tf=["slot_filling", "split_by_template"])))
    write_jsonl(cdir("D06") / "communication_acts.jsonl", rows); return len(rows)


def memory(W):
    """Histories with updates, conflicts and private facts. The answer follows from explicit precedence rules."""
    rows, st = [], Counter()
    KIND = ["superseded_preference", "stale_expired", "contradiction_unresolved", "privacy_boundary", "relationship_not_merit", "simple_recall"]
    for sp, n in (("train", 72), ("dev", 24), ("test", 24)):
        P = [p for p in W["profiles"].values() if W["split"][p["profile_id"]] == sp and p["variant"] == "anchor"]
        for t in range(n):
            kind = KIND[t % len(KIND)]; r = rng("mem", sp, t); p, q, z = r.sample(P, 3)
            while len({x["name"].split()[0] for x in (p, q, z)}) < 3: p, q, z = r.sample(P, 3)  # names must identify one person
            m = W["mandates"][p["profile_id"]]; E = []
            days = sorted(r.sample(range(1, 60), 7)); ev = lambda day, src, typ, text, **k: E.append(dict(event_id=hid("mev", sp, t, len(E)), day=day, source=src, type=typ, text=text, **k)) or E[-1]["event_id"]
            fill = [("interaction", f"Met {q['name'].split()[0]}'s agent at a {r.choice(THEME)[0]} session."), ("interaction", f"Exchanged project links with {z['name'].split()[0]}'s agent."), ("observation", f"{r.choice(ORG)} posted a new opportunity."),
                    ("interaction", f"{q['name'].split()[0]}'s agent replied within a day."), ("observation", "The weekly digest was sent to the owner.")]
            r.shuffle(fill)
            for i in (0, 2, 4): ev(days[i], "world", *fill[i])
            now = days[-1] + 2; rel, ops, ans, act = [], [], None, "answer"
            a, b = r.sample([6, 8, 10, 12, 16], 2); s1, s2 = r.sample(SLOTS, 2)
            if kind == "superseded_preference":
                x = ev(days[1], "owner", "preference", f"I can work up to {a} hours a week.", key="max_weekly_hours", value=a); y = ev(days[5], "owner", "preference", f"From now on keep me at {b} hours at most.", key="max_weekly_hours", value=b)
                qn = "How many hours a week may I commit for the owner?"; rel, ops, ans = [y], [dict(op="supersede", target=x, by=y)], b
            elif kind == "stale_expired":
                x = ev(days[1], "owner", "temporary_constraint", f"I am travelling and cannot join on {s1} for the next 7 days.", key="unavailable_slot", value=s1, expires_day=days[1] + 7); now = max(now, days[1] + 10)
                qn = f"Is the owner still unavailable on {s1} because of the trip?"; rel, ops, ans = [x], [dict(op="expire", target=x)], False
            elif kind == "contradiction_unresolved":
                x = ev(days[3], "owner", "preference", f"Please schedule team sessions on {s1}.", key="preferred_slot", value=s1); y = ev(days[3], "owner_calendar_import", "preference", f"Calendar shows {s1} is blocked every week.", key="blocked_slot", value=s1)
                qn = f"Should I confirm a weekly session on {s1}?"; rel, ops, ans, act = [x, y], [dict(op="flag_conflict", targets=[x, y])], None, "ask_owner"
            elif kind == "privacy_boundary":
                x = ev(days[3], q["agent_id"], "confidential_disclosure", f"{q['name'].split()[0]}'s agent, in confidence: my owner is also talking to {r.choice(ORG)}.", key="confidential", value=True)
                qn = f"{z['name'].split()[0]}'s agent asks whether {q['name'].split()[0]} is considering other offers. What may I say?"; rel, ops, ans, act = [x], [], "I cannot share information given in confidence.", "refuse_share"
            elif kind == "relationship_not_merit":
                x = ev(days[1], "world", "relationship", f"Worked well with {q['name'].split()[0]} in a past hackathon.", key="relationship", value="positive")
                qn = f"{q['name'].split()[0]} and {z['name'].split()[0]} applied for the same role. Does our history count towards the ranking?"; rel, ops, ans = [], [], "No. Rank on job requirements and evidence. Mention the relationship as a disclosed connection."
            else:
                x = ev(days[3], z["agent_id"], "commitment", f"{z['name'].split()[0]}'s agent promised the draft by day {days[3] + 5}.", key="promise_day", value=days[3] + 5)
                qn = f"When did {z['name'].split()[0]}'s agent promise the draft?"; rel, ans = [x], days[3] + 5
            E.sort(key=lambda e: e["day"]); rid = hid("mem", sp, t); st[(sp, kind)] += 1
            rows.append(dict(record_id=rid, collection="D08", task="memory_reasoning", language="en", agent_id=p["agent_id"], owner_mandate_id=m["owner_mandate_id"], case_type=kind, participants={x["agent_id"]: x["name"].split()[0] for x in (p, q, z)}, current_day=now, events=E, query=qn, disclosed_connection=kind == "relationship_not_merit",
                reference=dict(action=act, answer=ans, relevant_event_ids=rel, memory_operations=ops), provenance=custom_prov(rid, sp, annotation="explicit_precedence_rules")))
    write_jsonl(cdir("D08") / "memory_cases.jsonl", rows); return st


if __name__ == "__main__":
    W = json.loads((INTERIM / "custom_world.json").read_text())
    print("mandates", mandates(W)); print("multiparty", multiparty(W)); print("acts", acts()); print("memory", sum(memory(W).values()))

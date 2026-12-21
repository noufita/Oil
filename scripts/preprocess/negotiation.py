"""JobInterview, CaSiNo and (isolated) Deal-or-No-Deal -> D06, with utilities recomputed from the raw preferences."""
import itertools, re, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *

SAL, HOL = range(20, 51), range(2, 7)
WP, CO, PO = ["Tokyo", "Seoul", "Beijing", "Sydney"], ["Google", "Facebook", "Apple", "Amazon"], ["Engineer", "Manager", "Designer", "Sales"]


def ji_tables(u):
    q = {x["name"]: x for x in u["utilities"]}
    lin = lambda x: np.array([(v - x["min"]) / (x["max"] - x["min"]) if u["role"] == "worker" else (x["max"] - v) / (x["max"] - x["min"])
                              for v in range(x["min"], x["max"] + 1)]) * x["weight"]
    dis = lambda x, opts: np.array([next(o["weight"] for o in x["options"] if o["name"] == n) for n in opts]) * x["weight"]
    pos = np.array([[next(o["weight"] for o in q["Position"]["options"] if o["names"] == {"Position": p, "Company": c}) for c in CO] for p in PO])
    return lin(q["Salary"]), lin(q["Weekly holiday"]), dis(q["Workplace"], WP), dis(q["Company"], CO), pos * q["Position"]["weight"]


def ji_score(t, b):
    """Utility of a complete bid; None when the bid is incomplete or outside the declared domain."""
    try:
        sal, hol = float(b["Salary"]), float(b["Weekly holiday"])
        if not (SAL[0] <= sal <= SAL[-1] and HOL[0] <= hol <= HOL[-1]):
            return None
        # A few workers offered fractions (e.g. 35.5). Both issues are linear, so interpolation is exact.
        return float(np.interp(sal, SAL, t[0]) + np.interp(hol, HOL, t[1]) + t[2][WP.index(b["Workplace"])]
                     + t[3][CO.index(b["Company"])] + t[4][PO.index(b["Position"]), CO.index(b["Company"])])
    except (KeyError, ValueError, TypeError):
        return None


def ji_grid(t):
    return (t[0][:, None, None, None, None] + t[1][None, :, None, None, None] + t[2][None, None, :, None, None]
            + t[3][None, None, None, :, None] + t[4].T[None, None, None, :, :]).ravel()


def partition_workers(dialogues):
    """Assign workers (not dialogues) to splits. The worker graph is one giant component, so crossing dialogues are dropped.

    Highly connected workers anchor train. Light workers are moved greedily to test, then dev, whenever that keeps more
    within-split dialogues relative to the train dialogues it costs."""
    adj, deg = defaultdict(Counter), Counter()
    for a, b in dialogues:
        if a != b:
            adj[a][b] += 1; adj[b][a] += 1; deg[a] += 1; deg[b] += 1
    part = {w: "train" for w in adj}
    for name, target in (("test", 200), ("dev", 150)):
        inside = 0
        while inside < target:
            best = None
            for w, sp in part.items():
                if sp != "train" or deg[w] > 60:
                    continue
                gain = sum(n for v, n in adj[w].items() if part[v] == name)
                cost = sum(n for v, n in adj[w].items() if part[v] == "train")
                key = (gain + 0.5) / (cost + 1)
                if best is None or (key, w) > best[:2]:
                    best = (key, w, gain)
            if best is None:
                break
            part[best[1]] = name; inside += best[2]
    return part


def jobinterview():
    with zipfile.ZipFile(RAW / "jobinterview/data.zip") as z:
        d = json.loads(z.read("data.json"))
    pw = lambda w: hid("person", "jobinterview", w)
    usable = lambda x: x["status"] != "aborted" and x["comments"] and (x["status"] != "completed" or sum(bool(s["accepted"]) for s in x["solutions"]) == 1)
    part = partition_workers([tuple(u["worker_id"] for u in x["users"]) for x in d if usable(x)])
    rows, st = [], Counter()
    for x in d:
        us = {u["id"]: u for u in x["users"]}; ids = list(us)
        T = {i: ji_tables(us[i]) for i in ids}
        ev = []
        for c in x["comments"]:
            t, h = scrub(c["body"]); st["pii_redactions"] += h
            ev.append((c["created_at"], 0, dict(speaker=us[c["user_id"]]["role"], act="message", text=t)))
        for s in x["solutions"]:
            ev.append((s["created_at"], 1, dict(speaker=us[s["user_id"]]["role"], act="offer", offer=s["body"], accepted=bool(s["accepted"]),
                       utilities={us[i]["role"]: None if (v := ji_score(T[i], s["body"])) is None else round(v, 4) for i in ids})))
        ev = [e for _, _, e in sorted(ev, key=lambda e: e[:2])]
        acc = [e for e in ev if e.get("accepted")]
        issues = []
        if us[ids[0]]["worker_id"] == us[ids[1]]["worker_id"]: issues.append("same_worker_on_both_sides")
        if not x["comments"]: issues.append("no_messages")
        if x["status"] == "completed" and len(acc) != 1: issues.append("completed_without_single_accepted_offer")
        if x["status"] != "completed" and acc: issues.append("accepted_offer_in_unfinished_dialogue")
        if any(None in e["utilities"].values() for e in ev if e["act"] == "offer"): issues.append("offer_outside_domain")
        if x["status"] == "aborted": issues.append("aborted_session")
        for i in issues: st["issue:" + i] += 1
        ga, gb = ji_grid(T[ids[0]]), ji_grid(T[ids[1]])
        ref = dict(max_joint_utility=round(float((ga + gb).max()), 4), max_nash_product=round(float((ga * gb).max()), 4))
        out = None
        if len(acc) == 1 and None not in acc[0]["utilities"].values():
            ua, ub = (acc[0]["utilities"][us[i]["role"]] for i in ids)
            out = dict(agreement=acc[0]["offer"], utilities=acc[0]["utilities"], joint_utility=round(ua + ub, 4),
                       joint_efficiency=round((ua + ub) / ref["max_joint_utility"], 4),
                       pareto_optimal=not bool(((ga >= ua + 1e-4) & (gb >= ub + 1e-4)).any()))
            st["agreements"] += 1; st["pareto_optimal"] += out["pareto_optimal"]
        ps = {part.get(us[i]["worker_id"], "excluded") for i in ids}
        sp = ps.pop() if len(ps) == 1 else "excluded"
        reason = ";".join(issues) or ("crosses_worker_partition" if sp == "excluded" else None)
        rows.append(dict(record_id=hid("neg", "ji", x["id"]), collection="D06", task="negotiation_dialogue", language="en",
            conversation_id=hid("conv", "ji", x["id"]), domain="job_offer", n_parties=2, status=x["status"],
            participants=[dict(person_id=pw(us[i]["worker_id"]), role=us[i]["role"], private_utilities=us[i]["utilities"],
                               reservation_value=None) for i in ids],
            events=ev, outcome=out, reference=ref, quality_flags=issues,
            label_note="Observed human behaviour, not an optimal policy. Reservation values were not collected by the source.",
            provenance=provenance("jobinterview", x["id"], sp, origin="real_human_data", annotation="logged_human_actions",
                transformations=["worker_id_pseudonymised", "assignment_id_dropped", "pii_scrub", "utility_recomputed", "worker_disjoint_partition"],
                training_eligible=not issues, exclusion_reason=reason)))
        st[f"split:{sp}"] += 1; st[f"usable:{sp}"] += not issues
    write_jsonl(cdir("D06") / "jobinterview.jsonl.gz", rows)
    st["workers"] = len(part); st["workers_by_split"] = dict(Counter(part.values()))
    return dict(st)


PTS = {"High": 5, "Medium": 4, "Low": 3}


def casino():
    base = {x["dialogue_id"]: x for x in json.loads((RAW / "casino/data/casino.json").read_text())}
    split = {x["dialogue_id"]: s for s, f in (("train", "train"), ("dev", "valid"), ("test", "test"))
             for x in json.loads((RAW / f"casino/data/split/casino_{f}.json").read_text())}
    act = {"Submit-Deal": "offer", "Accept-Deal": "accept", "Reject-Deal": "reject", "Walk-Away": "walk_away"}
    rows, st = [], Counter()
    for did, x in base.items():
        P = x["participant_info"]; A, B = "mturk_agent_1", "mturk_agent_2"
        pts = {a: {i: PTS[v] for v, i in P[a]["value2issue"].items()} for a in (A, B)}
        score = lambda a, own: sum(pts[a][i] * int(n) for i, n in own.items())
        ann = {}
        for t, labs in x.get("annotations") or []:
            ann.setdefault(t, labs.split(","))
        ev, last, final = [], None, None
        for l in x["chat_logs"]:
            k = act.get(l["text"], "message")
            t, h = scrub(l["text"]); st["pii_redactions"] += h
            e = dict(speaker=l["id"], act=k)
            if k == "message":
                e["text"] = t
                if l["text"] in ann: e["strategies"] = ann[l["text"]]
            elif k == "offer":
                me = {i: int(n) for i, n in l["task_data"]["issue2youget"].items()}; ot = {i: int(n) for i, n in l["task_data"]["issue2theyget"].items()}
                o = B if l["id"] == A else A
                e["offer"] = {l["id"]: me, o: ot}; e["utilities"] = {a: score(a, e["offer"][a]) for a in (A, B)}
                e["feasible"] = all(me[i] + ot[i] == 3 for i in me); last = e
            elif k == "accept":
                final = last
            ev.append(e)
        rec = final["utilities"] if final else {A: 5, B: 5}
        rep = {a: P[a]["outcomes"]["points_scored"] for a in (A, B)}
        ok = rec == rep; st["utility_match"] += ok; st["utility_mismatch"] += not ok
        allo = [(sum(pts[A][i] * n for i, n in zip(pts[A], c)), sum(pts[B][i] * (3 - n) for i, n in zip(pts[A], c)))
                for c in itertools.product(range(4), repeat=3)]
        flags = [] if ok else ["utility_mismatch"]
        if final and not final["feasible"]: flags.append("infeasible_agreement")
        st["agreements"] += bool(final); st["walk_away"] += any(e["act"] == "walk_away" for e in ev)
        pareto = bool(final) and not any(p >= rec[A] and q >= rec[B] and (p, q) != (rec[A], rec[B]) for p, q in allo)
        st["pareto_optimal"] += pareto
        rows.append(dict(record_id=hid("neg", "casino", did), collection="D06", task="negotiation_dialogue", language="en",
            conversation_id=hid("conv", "casino", did), domain="resource_division", n_parties=2, status="completed" if final else "walk_away",
            participants=[dict(person_id=None, role=a, private_utilities=pts[a], stated_reasons={k: scrub(v)[0] for k, v in P[a]["value2reason"].items()},
                               reservation_value=5) for a in (A, B)],
            events=ev, outcome=dict(agreement=final["offer"], utilities=rec, joint_utility=sum(rec.values()), pareto_optimal=pareto) if final else None,
            reference=dict(max_joint_utility=max(p + q for p, q in allo)), quality_flags=flags, reported_points=rep,
            label_note="Observed human behaviour, not an optimal policy.",
            provenance=provenance("casino", did, split[did], origin="real_human_data",
                annotation="logged_human_actions" + ("+human_strategy_annotation" if ann else ""),
                transformations=["demographics_removed", "personality_removed", "pii_scrub", "utility_recomputed", "official_split_kept"],
                training_eligible=not flags, exclusion_reason=";".join(flags) or None)))
        st["split:" + split[did]] += 1; st["with_strategies"] += bool(ann)
    write_jsonl(cdir("D06") / "casino.jsonl.gz", rows)
    return dict(st)


def dealornodeal():
    """Non-commercial. Written only to datasets/restricted, which is git-ignored and unreachable from the loader."""
    st, rows = Counter(), []
    tag = lambda n, l: re.search(rf"<{n}> (.*?) </{n}>", l).group(1)
    for sp, f in (("train", "train"), ("dev", "val"), ("test", "test")):
        for i, l in enumerate((RAW / f"dealornodeal/src/data/negotiate/{f}.txt").read_text().splitlines()):
            me, ot = [list(map(int, tag(t, l).split())) for t in ("input", "partner_input")]
            out = re.findall(r"item(\d)=(\d+)", tag("output", l))
            agr = None
            if len(out) == 6:
                a, b = [int(n) for _, n in out[:3]], [int(n) for _, n in out[3:]]
                feas = all(p + q == c for p, q, c in zip(a, b, me[::2]))
                agr = dict(mine=a, theirs=b, feasible=feas, my_utility=sum(n * v for n, v in zip(a, me[1::2])), their_utility=sum(n * v for n, v in zip(b, ot[1::2])))
                st["infeasible"] += not feas
            rows.append(dict(record_id=hid("neg", "dnd", sp, i), collection="D06", task="negotiation_dialogue", language="en",
                scenario_group=hid("scen", *sorted([str(me), str(ot)])), counts=me[::2], my_values=me[1::2], their_values=ot[1::2],
                dialogue=tag("dialogue", l), outcome=agr,
                provenance=provenance("dealornodeal", f"{f}:{i}", sp, origin="real_human_data", annotation="logged_human_actions",
                    transformations=["utility_recomputed", "official_split_kept"], exclusion_reason="non_commercial_licence")))
            st["perspectives:" + sp] += 1; st["agreements"] += bool(agr)
    g = defaultdict(set)
    for r in rows: g[r["scenario_group"]].add(r["provenance"]["split"])
    st["scenario_groups"] = len(g); st["scenario_groups_crossing_official_splits"] = sum(len(v) > 1 for v in g.values())
    write_jsonl(RESTRICTED / "noncommercial/dealornodeal.jsonl.gz", rows)
    return dict(st)


if __name__ == "__main__":
    rep = dict(jobinterview=jobinterview(), casino=casino(), dealornodeal=dealornodeal())
    write_json(REPORTS / "prep_negotiation.json", rep); print(json.dumps(rep, indent=1))

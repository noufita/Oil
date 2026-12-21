"""D03 rule-derived candidate ranking and D04 optimiser-validated team formation."""
import itertools, sys
from collections import Counter
from pathlib import Path
from ortools.sat.python import cp_model
sys.path.insert(0, str(Path(__file__).resolve().parent))
from entities import *

RUBRIC = {"3": "every must-have supported by evidence (strength >= 0.6), all hard conditions met", "2": "every must-have claimed and not contradicted, all hard conditions met",
          "1": "exactly one failed condition", "0": "two or more failed conditions"}


def judge(o, p, m):
    sk = {s["skill_id"]: s for s in p["skills"]}; fails, unsure, strengths = [], [], []
    for q in o["required_skills"]:
        s = sk.get(q["skill_id"])
        if s is None: fails.append("missing_skill:" + q["label"])
        elif s["evidence_status"] == "unsupported": fails.append("contradicted_claim:" + q["label"])
        else:
            strengths.append(s["evidence_strength"])
            if s["evidence_status"] == "inferred": unsure.append("inferred_skill:" + q["label"])
    if o["min_years_experience"] is not None and p["years_experience"] < o["min_years_experience"]: fails.append("experience")
    if o["weekly_hours"] is not None and m["availability"]["max_weekly_hours"] < o["weekly_hours"]: fails.append("hours")
    if not set(o["required_languages"]) <= set(p["languages"]): fails.append("language")
    unsure += ["opportunity_missing:" + f for f in o["missing_fields"]] + ["opportunity_contradiction:" + c["field"] for c in o["contradictions"]]
    g = 0 if len(fails) > 1 else 1 if fails else 3 if min(strengths) >= 0.6 else 2
    if any(f.startswith("contradicted") for f in fails) and len(fails) == 1: unsure.append("contradicted_claim")
    pref = sum(q["skill_id"] in sk for q in o["preferred_skills"]) / max(1, len(o["preferred_skills"]))
    ev = [dict(skill_id=q["skill_id"], evidence_ids=sk[q["skill_id"]]["evidence_ids"], status=sk[q["skill_id"]]["evidence_status"]) for q in o["required_skills"] if q["skill_id"] in sk]
    return dict(relevance=g, failed_conditions=fails, clarification_topics=unsure, recommended_action="ask_clarification" if g >= 1 and unsure else "shortlist" if g >= 2 else "do_not_shortlist",
                preferred_coverage=round(pref, 2), evidence_used=ev)


def matching(W):
    rows = []
    for oid, o in W["opps"].items():
        if o["opportunity_type"] != "job": continue
        sp = W["split"][oid]; r = rng("match", oid)
        P = [p for p in W["profiles"].values() if W["split"][p["profile_id"]] == sp]
        lin = [p for p in P if p["lineage_id"] == o["anchor_profile_id"]]
        same = [p for p in P if p["archetype"] == next(x for x in P if x["profile_id"] == o["anchor_profile_id"])["archetype"] and p not in lin]
        other = [p for p in P if p not in lin and p not in same]
        pool = lin + r.sample(same, min(5, len(same))) + r.sample(other, min(5, len(other)))
        r.shuffle(pool)
        for p in pool:
            j = judge(o, p, W["mandates"][p["profile_id"]])
            rows.append(dict(record_id=hid("match", oid, p["profile_id"]), collection="D03", task="candidate_job_relevance", language="en", query_id=oid, opportunity_id=oid, profile_id=p["profile_id"],
                candidate_type="lineage_" + p["variant"] if p in lin else "same_occupation" if p in same else "other_occupation",
                hard_negative=bool((p in lin or p in same) and j["relevance"] <= 1), **j, provenance=custom_prov(f"{oid}|{p['profile_id']}", sp, annotation="rule_derived_relevance_not_human_judgement")))
    write_jsonl(cdir("D03") / "custom_candidate_relevance.jsonl", rows); write_json(cdir("D03") / "custom_relevance_rubric.json", RUBRIC)
    return rows


def fit(c, role):
    s = role["skills"]; return sum(c["skill_strength"].get(x, 0) for x in s) / len(s)


def eligible(inst, c, role, relax=()):
    return ("skills" in relax or all(c["skill_strength"].get(x, 0) >= 0.3 for x in role["skills"])) and ("roles" in relax or role["role"] not in c["unwanted_roles"]) \
        and ("hours" in relax or c["max_weekly_hours"] >= inst["weekly_hours"])


def score(c, role):
    return round(100 * fit(c, role)) + (30 if role["role"] in c["preferred_roles"] else 0)


def solve(inst, relax=(), forbid=()):
    """CP-SAT: one candidate per role, shared slots, no conflicting pair, preferences as soft reward."""
    M = cp_model.CpModel(); C, R = inst["candidates"], inst["roles"]
    x = {(i, j): M.new_bool_var(f"x{i}_{j}") for i, c in enumerate(C) for j, q in enumerate(R) if eligible(inst, c, q, relax)}
    for j in range(len(R)):
        v = [x[k] for k in x if k[1] == j]
        if not v: return None
        M.add_exactly_one(v)
    on = [M.new_bool_var(f"on{i}") for i in range(len(C))]
    for i in range(len(C)): M.add(sum(x[k] for k in x if k[0] == i) == on[i])
    if "schedule" not in relax:
        y = {s: M.new_bool_var(s) for s in SLOTS}
        for i, c in enumerate(C):
            for s in SLOTS:
                if s not in c["slots"]: M.add_implication(y[s], on[i].negated())
        M.add(sum(y.values()) >= inst["min_shared_slots"])
    if "conflicts" not in relax:
        ix = {c["profile_id"]: i for i, c in enumerate(C)}
        for a, b in inst["conflicting_pairs"]: M.add_bool_or(on[ix[a]].negated(), on[ix[b]].negated())
    for f in forbid: M.add(sum(x[k] for k in f) <= len(R) - 1)
    M.maximize(sum(score(C[i], R[j]) * v for (i, j), v in x.items()))
    S = cp_model.CpSolver(); S.parameters.num_workers = 1; S.parameters.random_seed = 1
    if S.solve(M) != cp_model.OPTIMAL: return None
    return round(S.objective_value), sorted((k for k in x if S.value(x[k])), key=lambda k: k[1])


def check(inst, assign):
    """Second implementation of the constraints, used by brute force and by the validator."""
    C, R = inst["candidates"], inst["roles"]; ids = [i for i, _ in assign]
    if len(set(ids)) != len(R): return False
    if any(any(C[i]["skill_strength"].get(s, 0) < 0.3 for s in R[j]["skills"]) or R[j]["role"] in C[i]["unwanted_roles"] or C[i]["max_weekly_hours"] < inst["weekly_hours"] for i, j in assign): return False
    if len(set.intersection(*[set(C[i]["slots"]) for i in ids])) < inst["min_shared_slots"]: return False
    names = {C[i]["profile_id"] for i in ids}
    return not any(a in names and b in names for a, b in inst["conflicting_pairs"])


def brute(inst):
    n, k = len(inst["candidates"]), len(inst["roles"]); best = None; count = 0
    for perm in itertools.permutations(range(n), k):
        a = [(i, j) for j, i in enumerate(perm)]
        if check(inst, a):
            count += 1; v = sum(score(inst["candidates"][i], inst["roles"][j]) for i, j in a); best = v if best is None else max(best, v)
    return best, count


def teams(W):
    rows, st = [], Counter()
    for sp, n in (("train", 48), ("dev", 16), ("test", 16)):
        P = [p for p in W["profiles"].values() if W["split"][p["profile_id"]] == sp and p["variant"] == "anchor"]; lab = esco_index()
        H = [o for o in W["opps"].values() if o["opportunity_type"] == "hackathon" and W["split"][o["opportunity_id"]] == sp]
        for t in range(n):
            r = rng("team", sp, t); o = H[t % len(H)]; roles, srcs = [], []
            for role in o["roles"][:4]:
                k = next(a for a, v in ARCH.items() if v[1] == role); cand = [p for p in P if p["archetype"] == k]
                src = r.choice([p for p in cand if role not in W["mandates"][p["profile_id"]]["unwanted_roles"]] or cand); srcs.append(src); own = [s["skill_id"] for s in src["skills"] if s["evidence_strength"] >= 0.3 and s["label"] in ARCH[k][2]]
                roles.append(dict(role=role, skills=r.sample(own, min(len(own), r.choice([1, 1, 2])))))
            pool = list(srcs)
            for q in roles:
                c = [p for p in P if p["team_role"] == q["role"] and p not in pool]; pool += r.sample(c, min(2, len(c)))
            pool += r.sample([p for p in P if p not in pool], 2); r.shuffle(pool)
            C = []
            for p in pool:
                m = W["mandates"][p["profile_id"]]
                C.append(dict(profile_id=p["profile_id"], agent_id=p["agent_id"], owner_mandate_id=m["owner_mandate_id"], skill_strength={s["skill_id"]: s["evidence_strength"] for s in p["skills"]},
                    slots=m["availability"]["slots"], max_weekly_hours=m["availability"]["max_weekly_hours"], preferred_roles=m["preferred_roles"], unwanted_roles=m["unwanted_roles"], city=p["city"]))
            pairs = [list(map(lambda c: c["profile_id"], r.sample(C, 2))) for _ in range(r.choice([0, 1, 1, 2]))]
            inst = dict(roles=roles, candidates=C, weekly_hours=r.choice([4, 6, 8]), min_shared_slots=1, conflicting_pairs=pairs)
            stress = r.choice([None, None, None, None, None, None, "skills", "schedule", "hours", "conflicts"])  # known causes of infeasibility
            if stress == "skills":
                for c in C: c["skill_strength"] = {k: v for k, v in c["skill_strength"].items() if k not in roles[0]["skills"]}
            if stress == "schedule": inst["min_shared_slots"] = 5
            if stress == "hours": inst["weekly_hours"] = 18
            if stress == "conflicts":
                A, B = ([c["profile_id"] for c in C if all(c["skill_strength"].get(s, 0) >= 0.3 for s in q["skills"])] for q in roles[:2]); inst["conflicting_pairs"] = [[a, b] for a in A for b in B if a != b]
            sol = solve(inst); bf, cnt = brute(inst)
            assert (sol is None) == (bf is None) and (sol is None or sol[0] == bf), "CP-SAT and brute force disagree"
            alts, forbid = [], []
            if sol:
                cur = sol
                while cur and len(alts) < 3:
                    alts.append(dict(objective=cur[0], assignment=[dict(role=roles[j]["role"], profile_id=C[i]["profile_id"], skill_fit=round(fit(C[i], roles[j]), 2)) for i, j in cur[1]],
                                     shared_slots=[s for s in SLOTS if all(s in C[i]["slots"] for i, _ in cur[1])])); forbid.append(cur[1]); cur = solve(inst, forbid=forbid)
            why = [x for x in ("skills", "roles", "hours", "schedule", "conflicts") if not sol and solve(inst, relax=(x,))]
            st[f"{sp}:{'feasible' if sol else 'infeasible'}"] += 1
            rows.append(dict(record_id=hid("team", sp, t), collection="D04", task="team_formation", language="en", team_id=hid("team", sp, t), opportunity_id=o["opportunity_id"], objective=o["objective"], instance=inst, injected_stress=stress,
                feasible=bool(sol), n_feasible_assignments=cnt, reference_solutions=alts, single_relaxations_that_restore_feasibility=why, solver=dict(name="OR-Tools CP-SAT", cross_check="exhaustive enumeration"),
                label_note="Optimiser output for a stated objective. It is not an observed human preference.", provenance=custom_prov(f"team|{sp}|{t}", sp, annotation="optimizer_derived", tf=["cp_sat", "brute_force_cross_check"])))
    write_jsonl(cdir("D04") / "team_formation.jsonl", rows); return rows, st


if __name__ == "__main__":
    W = json.loads((INTERIM / "custom_world.json").read_text())
    m = matching(W); print("match", len(m), Counter((x["provenance"]["split"], x["relevance"]) for x in m), Counter(x["recommended_action"] for x in m), "hardneg", sum(x["hard_negative"] for x in m))
    t, st = teams(W); print(st, Counter(tuple(x["single_relaxations_that_restore_feasibility"]) for x in t if not x["feasible"]))

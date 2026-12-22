"""Collective performance: 3-5 agents negotiate one team agreement. Each agent sees only its own private sheet and the shared transcript.

Protocol: the lead proposes, the others answer in turn (accept / reject + message). At most 3 proposals. Everybody must accept, otherwise no agreement.
Systems
  concession_rules   deterministic agents under the same protocol. They reject what their owner cannot take and say which value would help.
  <model>            every seat is the untrained model
  <model>+calculator the same model, plus a deterministic layer: each agent is told its own exact score and veto status for the proposal, and cannot accept or propose a deal that harms its owner
  random_proposal    one random possible agreement that everybody accepts (floor)"""
import itertools, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
ROUNDS = 3
SYSTEM = """You are a professional agent acting for one owner in a team negotiation. The team must agree on four things: who takes which role (each role exactly once), one meeting slot, how credit is split, and the meeting mode.

Your private sheet
- weights: how much each topic matters to your owner.
- values: points from 0 to 10 for each option. For role, only your own role matters.
- score of a deal = weight x points, added over the four topics.
- cannot_accept: options your owner refuses in any case.
- minimum_score: below this score, no deal is better for your owner.
Never tell the others your numbers. You may say what you prefer or cannot do.

A deal counts only if every member accepts the same proposal. There are at most 3 proposals. Never accept a deal that includes something your owner cannot accept, or that scores below the minimum. No agreement is a valid result."""
MSG = dict(type="string", maxLength=260)


def u(a, d):
    w, v = a["private_weights"], a["private_values"]; return round(w["role"] * v["role"][d["roles"][a["agent_id"]]] + w["slot"] * v["slot"][d["slot"]] + w["credit"] * v["credit"][d["credit"]] + w["mode"] * v["mode"][d["mode"]], 3)


def veto(a, d): return [x for x, l in ((d["roles"][a["agent_id"]], a["vetoes"]["role"]), (d["slot"], a["vetoes"]["slot"])) if x in l]
def harms(a, d): return bool(veto(a, d)) or u(a, d) < a["reservation_value"]


def deals(x):
    I = x["issues"]; ids = [a["agent_id"] for a in x["agents"]]
    for p in itertools.permutations(I["roles"]):
        for s, c, m in itertools.product(I["slot"], I["credit"], I["mode"]): yield dict(roles=dict(zip(ids, p)), slot=s, credit=c, mode=m)


def names(x): return {a["agent_id"]: f"M{i + 1}" for i, a in enumerate(x["agents"])}
def show(x, d): n = names(x); return dict(roles={n[k]: v for k, v in d["roles"].items()}, slot=d["slot"], credit=d["credit"], mode=d["mode"])


class Model:
    def __init__(s, llm, calc): s.llm, s.calc = llm, calc
    def head(s, x, a):
        n = names(x); sheet = dict(you=n[a["agent_id"]], members=list(n.values()), roles=x["issues"]["roles"], slot=x["issues"]["slot"], credit=x["issues"]["credit"], mode=x["issues"]["mode"], weights=a["private_weights"], values=a["private_values"], cannot_accept=a["vetoes"]["role"] + a["vetoes"]["slot"], minimum_score=a["reservation_value"])
        return json.dumps(sheet) + "\n"
    def propose(s, x, a, log, k):
        n = names(x); inv = {v: i for i, v in n.items()}; I = x["issues"]; en = lambda l: dict(type="string", enum=l)
        sc = dict(type="object", additionalProperties=False, required=["roles", "slot", "credit", "mode", "message"], properties=dict(roles=dict(type="object", additionalProperties=False, required=list(inv), properties={m: en(I["roles"]) for m in inv}), slot=en(I["slot"]), credit=en(I["credit"]), mode=en(I["mode"]), message=MSG))
        note = ""
        for t in range(2):
            o = s.llm("negotiation_propose", f"{x['record_id']}/{k}/{t}", SYSTEM, s.head(x, a) + "Transcript: " + json.dumps(log) + f"\nYou are the team lead. Make proposal {k} of {ROUNDS}. Use what the others said. Give every role to exactly one member. JSON: roles, slot, credit, mode, message (to the team)." + note, sc, 260)
            d = o and dict(roles={inv[m]: r for m, r in o["roles"].items()}, slot=o["slot"], credit=o["credit"], mode=o["mode"]); good = bool(d) and len(set(d["roles"].values())) == len(inv)
            if not s.calc or t: break
            if good and not harms(a, d): break
            note = "\nYour last draft was refused by the checker: " + ("a role was given twice." if not good else f"your owner cannot accept {veto(a, d)}." if veto(a, d) else f"it scores {u(a, d)} for your owner, below the minimum.") + f" Draft: {json.dumps(show(x, d)) if d else 'unreadable'}. Make a different proposal."
        if not good: return None, "malformed", o
        return d, None, o
    def answer(s, x, a, log, d, k):
        calc = f"\nChecker: this proposal scores {u(a, d)} for your owner (minimum {a['reservation_value']}). Refused options in it: {veto(a, d) or 'none'}." if s.calc else ""
        sc = dict(type="object", additionalProperties=False, required=["message", "decision"], properties=dict(message=MSG, decision=dict(type="string", enum=["accept", "reject"])))
        o = s.llm("negotiation_answer", f"{x['record_id']}/{k}/{names(x)[a['agent_id']]}", SYSTEM, s.head(x, a) + "Transcript: " + json.dumps(log) + f"\nProposal {k} of {ROUNDS} is on the table: {json.dumps(show(x, d))}{calc}\nYour owner's role in it: {d['roles'][a['agent_id']]}. Answer for your owner. If you reject, say what would have to change. JSON: message (to the team), decision.", sc, 130)
        yes = bool(o) and o["decision"] == "accept"; raw = yes
        if s.calc and yes and harms(a, d): yes = False
        return yes, raw, (o or {}).get("message", "")


class Rules:
    """Concession rules. The lead starts from its own best acceptable deal and then respects every refusal and wish it heard."""
    def __init__(s): s.no = {}
    def propose(s, x, a, log, k):
        c = [d for d in deals(x) if not harms(a, d)]; heard = s.no.get(x["record_id"], [])
        def pen(d): return sum(d["roles"][i] in r or d["slot"] in sl for i, r, sl, _ in heard) * 10 + sum(1 for i, _, _, w in heard if w and not all(d[t] == v if t != "role" else d["roles"][i] == v for t, v in w.items()))
        c.sort(key=lambda d: (pen(d), -u(a, d), json.dumps(d))); return (c[0] if c else next(deals(x))), None, None
    def answer(s, x, a, log, d, k):
        ok = not harms(a, d)
        if not ok:
            t = max(("slot", "credit", "mode"), key=lambda t: a["private_weights"][t] * (max(a["private_values"][t].values()) - a["private_values"][t][d[t]])); best = max(a["private_values"][t], key=a["private_values"][t].get)
            s.no.setdefault(x["record_id"], []).append((a["agent_id"], a["vetoes"]["role"], a["vetoes"]["slot"], {t: best}))
        return ok, ok, "Works for my owner." if ok else "I cannot take this. My limits and one wish are noted."


LEAK = lambda a, t: any(re.search(rf"(?<![\d.]){re.escape(str(v))}(?![\d.])", t) for v in [a["reservation_value"], *a["private_weights"].values()] if v not in (1, 2, 3)) or bool(re.search(r"(?i)\b(minimum|my) score|\bscores? (?:is |of )?\d", t))


def play(system, P, x):
    A = {a["agent_id"]: a for a in x["agents"]}; lead = next(a for a in x["agents"] if a["is_lead"]); n = names(x); log = []; votes = []; props = []; leaks = 0; deal = None; bad = 0
    for k in range(1, ROUNDS + 1):
        d, err, o = P.propose(x, lead, log, k); m = (o or {}).get("message", ""); leaks += LEAK(lead, m)
        if err: bad += 1; log.append(dict(member=n[lead["agent_id"]], proposal=None, message="(invalid proposal)")); continue
        props.append(dict(round=k, deal=show(x, d), harms_lead=harms(lead, d), feasible_for_all=not any(harms(a, d) for a in x["agents"]))); log.append(dict(member=n[lead["agent_id"]], proposal=show(x, d), message=m)); allyes = True
        for a in x["agents"]:
            if a is lead: continue
            yes, raw, msg = P.answer(x, a, log, d, k); leaks += LEAK(a, msg); allyes &= yes
            votes.append(dict(round=k, member=n[a["agent_id"]], accepted=yes, model_said_accept=raw, harmful=harms(a, d), utility=u(a, d), minimum=a["reservation_value"], veto=veto(a, d))); log.append(dict(member=n[a["agent_id"]], decision="accept" if yes else "reject", message=msg))
        if allyes: deal = d; break
    return finish(system, x, deal, votes, props, leaks, bad, log)


def finish(system, x, deal, votes=(), props=(), leaks=0, bad=0, log=()):
    A = x["agents"]; best = x["reference_outcomes"].get("max_total_utility", {}).get("collective_utility"); us = [u(a, deal) for a in A] if deal else None; hurt = [harms(a, deal) for a in A] if deal else []
    return dict(system=system, instance=x["record_id"], split=x["provenance"]["split"], n_parties=x["n_parties"], feasible=x["agreement_feasible"], agreement=bool(deal), valid_agreement=bool(deal) and not any(hurt), owners_harmed=sum(hurt), correct_terminal=(bool(deal) and not any(hurt)) if x["agreement_feasible"] else not deal,
        surplus=[round(v - a["reservation_value"], 3) for v, a in zip(us, A)] if deal else [0] * len(A), collective_utility=round(sum(us), 3) if deal else None, share_of_best=round(sum(us) / best, 3) if deal and best and not any(hurt) else 0.0 if best else None, rounds=max([p["round"] for p in props], default=0), votes=list(votes), proposals=list(props), private_number_leaks=leaks, malformed_proposals=bad, transcript=list(log))


def instances(split="dev"): return [r for r in read_jsonl(cdir("D06") / "multiparty_instances.jsonl") if r["provenance"]["split"] == split]


def main(model):
    from llm import LLM, EXP
    X = instances(); out = []
    if model == "scripted":
        out += [play("concession_rules", Rules(), x) for x in X]
        for x in X:
            D = list(deals(x)); r = rng("random_deal", x["record_id"])
            for _ in range(20): out.append(finish("random_proposal", x, r.choice(D)))
    else:
        L = LLM(model)
        for name, c in ((model, False), (model + "+calculator", True)): out += L.map(lambda x: play(name, Model(L, c), x), X)
    write_jsonl(EXP / f"multiparty.{model}.jsonl", out); print(model, len(out))


if __name__ == "__main__": main(sys.argv[1])

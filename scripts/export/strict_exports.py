"""Revision 1.1 exports. New files only: every V1 export stays as it was.

negotiation_action_prediction/observed_next_act_v1_1   acceptance moved to where it happened; CaSiNo rows marked when a speaker is also in train
negotiation_action_prediction/offer_response_v1_1      one row per answered offer: accept / reject / counter_offer / walk_away / keep_talking
negotiation_action_prediction/breakdown_v1_1           one row per dialogue: agreement or breakdown
dialogue_act_classification/icsi_speaker_disjoint      dev rows only by speakers who never appear in train
agent_action_selection/mandate_and_scenarios_v1_1      the field `instructs_agent` removed: it gave the answer away
exports/class_weights_v1_1.json                        balanced weights, capped, from the train rows"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "preprocess")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
from export_all import rows, tag, save, OUT
from negotiation import ji_tables, ji_score


def casino_repeat_people():
    """CaSiNo publishes no worker IDs, but its survey block is identical for the same worker: 846 distinct blocks, the number of workers in the paper.
    Used only to find people who sit in two splits. The survey block itself is never written anywhere."""
    raw = json.loads((RAW / "casino/data/casino.json").read_text()); sp = prev_split("casino_priority_pair_disjoint"); f = lambda p: json.dumps([p["demographics"], p["personality"]], sort_keys=True)
    P = {str(x["dialogue_id"]): {f(p) for p in x["participant_info"].values()} for x in raw}; who = defaultdict(set)
    for d, v in P.items(): who[sp[d]] |= v
    held = who["dev"] | who["test"]
    return dict(people=len(set().union(*P.values())), in_train={d for d, v in P.items() if sp[d] != "train" and v & who["train"]}, in_held_out={d for d, v in P.items() if sp[d] == "train" and v & held}, dialogues=dict(Counter(sp.values())),
                held_out_dialogues_with_a_train_person={s: sum(sp[d] == s and bool(P[d] & who["train"]) for d in P) for s in ("dev", "test")})


REP = casino_repeat_people()


def person_flag(r):
    if r["provenance"]["source"] != "casino": return False  # JobInterview splits are worker-disjoint
    d = r["provenance"]["original_id"]; return d in (REP["in_train"] if r["provenance"]["split"] != "train" else REP["in_held_out"])


def timeline(r):
    """Events with an explicit accept. JobInterview stores acceptance as a flag on the offer without a time; a session closes on acceptance, so it belongs at the end."""
    ev, acc = [], None
    for e in r["events"]:
        x = {k: e[k] for k in ("speaker", "act", "text", "offer") if k in e and (k != "text" or e["act"] == "message")}; ev.append(x)
        if e.get("accepted"): acc = e
    if acc: ev.append(dict(speaker=next(p["role"] for p in r["participants"] if p["role"] != acc["speaker"]), act="accept", accepted_offer=acc["offer"]))
    return ev


def score(r, me, offer):
    """Points for the reader's own side, scaled to 0-1 by the best deal that side could get."""
    if r["provenance"]["source"] == "casino": u = me["private_utilities"]; return round(sum(u[i] * n for i, n in offer[me["role"]].items()) / sum(3 * v for v in u.values()), 4)
    v = ji_score(ji_tables(dict(role=me["role"], utilities=me["private_utilities"])), offer); return None if v is None else round(v, 4)


def negotiation():
    nxt, resp, brk = [], [], []
    for f in ("D06/jobinterview.jsonl.gz", "D06/casino.jsonl.gz"):
        for sp, r in rows(f):
            ev = timeline(r); P = {p["role"]: p for p in r["participants"]}; k0 = dict(conversation_id=r["conversation_id"], person_overlap=person_flag(r)); late = 0
            for k in range(1, len(ev)):
                me = P[ev[k]["speaker"]]; nxt.append((sp, tag(r, **k0, turn=k, role=me["role"], private_utilities=me["private_utilities"], history=ev[max(0, k - 8):k], label=ev[k]["act"], label_offer=ev[k].get("offer"), label_meaning="observed human act, not an optimal act")))
            for k, e in enumerate(ev):
                if e["act"] != "offer": continue
                j = next((j for j in range(k + 1, len(ev)) if ev[j]["speaker"] != e["speaker"]), None)
                if j is None: continue  # nobody answered
                me = P[ev[j]["speaker"]]; lab = {"offer": "counter_offer", "message": "keep_talking"}.get(ev[j]["act"], ev[j]["act"]); mine = [score(r, me, x["offer"]) for x in ev[:k] if x["act"] == "offer"]
                if any(x["act"] == "offer" for x in ev[k + 1:j]): continue  # the offer was replaced before an answer
                resp.append((sp, tag(r, **k0, turn=j, role=me["role"], private_utilities=me["private_utilities"], offer=e["offer"], own_score=score(r, me, e["offer"]), best_earlier_score=max((m for m in mine if m is not None), default=None), n_offers_so_far=len(mine), n_turns=k, history=ev[max(0, j - 8):j], label=lab, label_meaning="observed human act, not an optimal act")))
            brk.append((sp, tag(r, **k0, history=[e for e in ev if e["act"] not in ("accept", "walk_away")], label="agreement" if r["outcome"] else "breakdown", label_meaning="who ended a JobInterview session is not recorded")))
    st = {}
    for n, x in (("observed_next_act_v1_1", nxt), ("offer_response_v1_1", resp), ("breakdown_v1_1", brk)):
        inp = lambda q: norm(json.dumps([q.get("role"), q.get("private_utilities"), q["history"]], sort_keys=True, ensure_ascii=False)); T = {inp(q) for s, q in x if s == "train"}; n0 = len(x)
        x = [(s, q) for s, q in x if s == "train" or inp(q) not in T]  # openings such as "hello" with the same preferences
        b = save("negotiation_action_prediction", n, x, gz=True); st[n] = {s: dict(rows=len(v), labels=dict(Counter(q["label"] for q in v).most_common()), rows_with_person_overlap=sum(q["person_overlap"] for q in v)) for s, v in b.items()} | dict(dev_rows_dropped_as_seen_in_train=n0 - len(x))
    return st


def weights(c, cap=20):
    """n / (classes x count), capped so that a handful of rows cannot dominate a batch."""
    n = sum(c.values()); return {k: round(min(cap, n / (len(c) * v)), 3) for k, v in c.items()}


def main():
    st = dict(casino_participants={k: v for k, v in REP.items() if not isinstance(v, set)}, negotiation=negotiation())
    b = read_jsonl(OUT / "dialogue_act_classification/icsi.dev.jsonl.gz"); keep = [r for r in b if not r.get("speaker_in_train")]
    write_jsonl(OUT / "dialogue_act_classification/icsi_speaker_disjoint.dev.jsonl.gz", keep); st["icsi_speaker_disjoint_dev"] = dict(rows=len(keep), removed=len(b) - len(keep), rejection_rows=sum(r["professional_act"] == "rejection" for r in keep))
    for s in ("train", "dev"):
        R = read_jsonl(OUT / f"agent_action_selection/mandate_and_scenarios.{s}.jsonl"); n = 0
        for r in R:
            for e in [r["context"]["event"], *(h["event"] for h in r["context"]["history"])]: n += e.pop("instructs_agent", None) is not None
        write_jsonl(OUT / f"agent_action_selection/mandate_and_scenarios_v1_1.{s}.jsonl", R); st[f"instructs_agent_removed_{s}"] = n
    W = {n: weights(Counter(v["train"]["labels"])) for n, v in st["negotiation"].items()}; write_json(OUT / "class_weights_v1_1.json", dict(rule="n / (classes x count), at most 20", weights=W)); write_json(OUT / "export_statistics_v1_1.json", st); return st


if __name__ == "__main__": print(json.dumps(main(), indent=1))

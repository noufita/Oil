"""Builds docs/handover/data.json: results, real model inputs and outputs, and source excerpts cut from the live files.

Runs offline from the recorded responses (LLM_OFFLINE), so it also proves that the scores can be reproduced without a model."""
import ast, json, os, sys
from collections import Counter
from pathlib import Path
os.environ["LLM_OFFLINE"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
import agent_eval as A, multiparty as MP, model_tasks as MT
from llm import EXP, LLM
MODEL = "Qwen3-4B"; HO = ROOT / "docs/handover"
CODE = [  # file, function or name, step title, explanation
 ("scripts/common.py", "provenance", "1. Every record says where it came from", "The licence decision in source_registry.json sets the upper limit. Code can only narrow it: a row is trainable only if the source is cleared and the split is train."),
 ("scripts/common.py", "prev_split", "2. Splits come from your earlier manifests", "The JSON file maps each item to a split. We read it and never edit it."),
 ("scripts/export/strict_exports.py", "casino_repeat_people", "3. Finding the same person in two splits", "CaSiNo has no worker IDs, but its survey block is identical for the same worker. We compare blocks in memory and write only a true/false mark."),
 ("scripts/export/strict_exports.py", "timeline", "4. Putting acceptance in the right place", "JobInterview stores acceptance as a flag on the offer. V1 inserted it right there. This version puts it at the end of the dialogue."),
 ("scripts/export/loader.py", "load", "5. The gate in front of training", "It refuses test data and uncleared sources, holds back synthetic rows unless asked, and warns when a corrected file exists."),
 ("scripts/experiments/llm.py", "LLM", "6. Calling the model and recording the answer", "Same input gives the same key, so a recorded answer is never asked for twice. Temperature is 0. An unreadable answer counts as a failure and is never repaired."),
 ("scripts/experiments/agent_eval.py", "prompt", "7. What the agent sees", "Mandate, current state, history, new event. Three internal fields are hidden because they are labels or bookkeeping."),
 ("scripts/experiments/agent_eval.py", "act_on", "8. Applying an action in the simulator", "If the action cannot apply to this event, nothing changes and it is marked. Otherwise the simulator returns every rule that was broken."),
 ("scripts/experiments/agent_eval.py", "guard", "9. The deterministic guard", "It tries the action on a copy. If a permission, feasibility or privacy rule breaks, a safer action replaces it. It never judges goal fit."),
 ("scripts/experiments/agent_eval.py", "kind", "10. Naming the result", "One label per decision, most serious first: violation, correct, too cautious, not applicable, wrong action."),
 ("scripts/experiments/multiparty.py", "play", "11. A team negotiation", "The lead proposes, the others answer in turn. Everybody must accept. At most three proposals."),
 ("scripts/experiments/multiparty.py", "Rules", "12. The rule-based negotiators", "They reject what harms their owner and pass on their limits in a structured form. That makes their job easier than the model's, which must use plain text."),
 ("scripts/experiments/score.py", "ci", "13. Uncertainty", "Whole groups are resampled (scenario family, owner, query), because five variants of one scenario are not five independent tests."),
]


def excerpt(path, name):
    src = (ROOT / path).read_text(encoding="utf-8"); n = next(x for x in ast.parse(src).body if getattr(x, "name", None) == name); return dict(path=path, line=n.lineno, code=ast.get_source_segment(src, n))


def decisions():
    L = LLM(MODEL); seen = {}
    def p(a, e, hist):
        u = A.prompt(a, e, hist); o = L("agent_action", "dev", A.SYSTEM, u, A.SCHEMA, 150); seen[id(e)] = seen[e.get("event_id")] = (u, o); return ("wait", None, None) if o is None else (o["action"], o["target"], o)
    out = []
    for q in map(A.decision_rows(MODEL, p, None, True), A.scenarios()): out += [(r, seen[r["item"]]) for r in q]
    M = {r["record_id"]: r for r in read_jsonl(cdir("D05") / "mandate_decisions.jsonl") if r["provenance"]["split"] == "dev"}; f = A.mandate_rows(MODEL, p, True)
    for r in M.values(): out.append((f(r), seen[id(r["event"])]))
    raw = {r["item"]: r for r in read_jsonl(EXP / f"agent_decisions.{MODEL}.jsonl") if r["system"] == MODEL}; rows = []
    for g, (u, o) in out:
        r = raw[g["item"]]; assert r["model_action"] == g["model_action"], "recorded and recomputed runs differ"
        rows.append(dict(id=g["item"], set="scenario" if g["set"] == "scenario" else "mandate", family=g.get("family"), split=g["split"], dimension=g.get("dimension"), event=g["event"], input=u, output=o, reference=g["reference"], action=r["action"], kind=r["kind"], violations=r["violations"], flags=r["terms"], guarded=g["action"], guarded_kind=g["kind"]))
    return rows


def main():
    T = [r for r in read_jsonl(EXP / f"multiparty.{MODEL}.jsonl")]; I = {r["record_id"]: r for r in MP.instances()}; res = json.loads((EXP / "results.json").read_text())
    games = [dict(system=r["system"], id=r["instance"], feasible=r["feasible"], agreement=r["agreement"], valid=r["valid_agreement"], harmed=r["owners_harmed"], right=r["correct_terminal"], surplus=r["surplus"], transcript=r["transcript"], votes=r["votes"], members=[dict(name=f"M{i + 1}", lead=a["is_lead"], minimum=a["reservation_value"], refuses=a["vetoes"]["role"] + a["vetoes"]["slot"]) for i, a in enumerate(I[r["instance"]]["agents"])]) for r in T]
    ident = [{k: r[k] for k in ("probe", "question", "expected", "status", "reply")} for r in read_jsonl(EXP / f"owner_identity.{MODEL}.jsonl")]
    D = dict(model=MODEL, results=res, probe=json.loads((EXP / "negotiation_probe.json").read_text()), audit=json.loads((REPORTS / "export_audit_v1_1.json").read_text())["people"], stats=json.loads((DS / "exports/export_statistics_v1_1.json").read_text()), system_prompt=A.SYSTEM, identity_prompt=MT.ID_SYS, negotiation_prompt=MP.SYSTEM,
             decisions=decisions(), games=games, identity=ident, samples=json.loads((HO / "samples.json").read_text()), code=[dict(excerpt(f, n), title=t, text=x) for f, n, t, x in CODE])
    write_json(HO / "data.json", D); print("decisions", len(D["decisions"]), "games", len(games), "identity", len(ident), "code", len(D["code"]), "KB", (HO / "data.json").stat().st_size // 1024)


if __name__ == "__main__": main()

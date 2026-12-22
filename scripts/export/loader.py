"""Default training loader. It cannot reach restricted data, benchmarks, test rows or unreviewed Arabic drafts.

  from loader import load
  rows = load("skill_extraction", "skillspan_bio", "train")            # approved tier only
  rows = load("central_llm_sft", "chat", "train", include_pilot=True)  # opt in to synthetic pilot rows
"""
import sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import DS, read_jsonl, registry
TASKS = {"skill_extraction", "opportunity_extraction", "recruitment_ranking", "negotiation_action_prediction", "agent_action_selection", "central_llm_sft", "dialogue_act_classification"}
# V1 files stay loadable. The newer file fixes the problem named here.
SUPERSEDED = {("negotiation_action_prediction", "observed_next_act"): "observed_next_act_v1_1 (acceptance was placed too early in 338 training dialogues)",
              ("dialogue_act_classification", "icsi", "dev"): "icsi_speaker_disjoint (three dev speakers also appear in train)",
              ("agent_action_selection", "mandate_and_scenarios"): "mandate_and_scenarios_v1_1 (one input field gave the answer away)"}


def load(task, name, split, include_pilot=False):
    if split not in ("train", "dev"): raise PermissionError("Only train and dev load here. Test items are listed in datasets/evaluation/suites.")
    if task not in TASKS: raise PermissionError(f"{task!r} is not a training task.")
    base = DS / "exports" / task; newer = SUPERSEDED.get((task, name)) or SUPERSEDED.get((task, name, split))
    if newer: warnings.warn(f"{task}/{name} is superseded by {newer}.")
    p = next((x for x in (base / f"{name}.{split}.jsonl", base / f"{name}.{split}.jsonl.gz") if x.exists()), None)
    if p is None or p.resolve().parent != base.resolve(): raise FileNotFoundError(f"{task}/{name}.{split}")
    reg, out, held = registry(), [], 0
    for r in read_jsonl(p):
        m = r.get("meta") or {}
        if not m: raise PermissionError(f"{p.name} is an auxiliary file without per-row provenance. Read it directly.")
        if reg[m["source"]]["decision"] != "allow_training": raise PermissionError(f"{m['source']} is not cleared for training.")
        if m["tier"] == "pilot" and not include_pilot: held += 1; continue
        out.append(r)
    if held: warnings.warn(f"{held} synthetic pilot rows withheld. Human review is pending; pass include_pilot=True to use them.")
    return out

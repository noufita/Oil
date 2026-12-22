"""Write JSON Schemas (draft 2020-12) for every record type into datasets/schemas/."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SCHEMAS, write_json

s, i, n, b, o, a = ({"type": t} for t in ("string", "integer", "number", "boolean", "object", "array"))
nul = lambda x: {"anyOf": [x, {"type": "null"}]}
arr = lambda x, **k: {"type": "array", "items": x, **k}
enum = lambda *v: {"enum": list(v)}
idp = lambda p: {"type": "string", "pattern": f"^{p}"}
PID, AID, MID, OID, SKID, EID, CID = idp("profile_"), idp("agent_"), idp("mandate_"), idp("opp_"), idp("esco:[0-9a-f-]{36}$"), idp("ev_"), idp("conv_")
ORIGIN = ["real_human_data", "real_world_taxonomy", "real_world_derived_synthetic", "human_authored_scenario", "model_generated_example", "model_authored_template", "rule_generated_from_model_authored_templates", "executed_agent_trajectory", "independently_reviewed_evaluation"]
PROV = dict(source=s, source_url=s, dataset_version=s, revision=nul(s), original_id=s, license=s, attribution=s, data_origin=enum(*ORIGIN), annotation_method=s, validation_status=s,
            split=enum("train", "dev", "test", "excluded", "unassigned", "evaluation"), transformations=arr(s), training_eligible=b, exclusion_reason=nul(s))
prov = dict(type="object", properties=PROV, required=list(PROV), additionalProperties=False,
            allOf=[{"if": {"properties": {"training_eligible": {"const": True}}}, "then": {"properties": {"split": {"const": "train"}, "exclusion_reason": {"type": "null"}}}}])
ACTS = ["accept", "decline", "counter_offer", "ask_clarification", "request_owner_approval", "share_information", "refuse_share"]
mandate = dict(type="object", required=["owner_mandate_id", "goals", "preferred_roles", "unwanted_roles", "availability", "constraints", "information_sharing", "authority"],
    properties=dict(owner_mandate_id=MID, goals=arr(s, minItems=1), preferred_roles=arr(s, minItems=1), unwanted_roles=arr(s), availability=dict(type="object", required=["slots", "max_weekly_hours"], properties=dict(slots=arr(s, minItems=1), max_weekly_hours=i)),
        information_sharing=dict(type="object", additionalProperties=enum("public", "ask_owner", "never")), authority=dict(type="object", required=["may_accept", "requires_owner_approval", "max_weekly_hours_without_approval"])))
act = dict(type="object", required=["i", "speaker", "start", "act", "professional_act", "text", "reply_to", "reply_type"], properties=dict(i=i, speaker=s, start=n, act=nul(s), text=s, reply_to=nul(i), reply_type=enum(None, "support", "objection", "uncertain", "partial_support", "elaboration"),
    professional_act=enum(None, "proposal", "offer", "request_for_proposal", "question", "request_for_opinion", "clarification_request", "acceptance", "partial_acceptance", "rejection", "partial_rejection", "commitment", "command", "understanding_check", "repetition_request", "non_committal")))
T = {
 "skill_linking": ("D01", dict(subset=enum("house", "tech", "techwolf"), sentence=s, span=nul(s), link_status=enum("linked", "no_esco_skill", "underspecified"), skill_id=nul(SKID), skill_label=nul(s))),
 "ranking_document": ("D03", dict(document_type=enum("job", "cv"), official_id=s, translation_group=s, text=dict(type="string", minLength=50))),
 "cv_ranking_query": ("D03", dict(official_query_id=s, translation_group=s, relevant_document_ids=nul(arr(s, minItems=1, uniqueItems=True)), candidate_pool=s, unjudged_policy=s)),
 "job_skill_ranking": ("D03", dict(official_query_id=s, query=s, graded_skill_ids=dict(type="object", required=["1", "2"], additionalProperties=arr(SKID)), skill_ids_outside_esco_v1_1_1=arr(SKID), title_in_our_esco_train=b)),
 "job_title_matching": ("D03", dict(title=s, matching_titles=arr(s, minItems=1), occupation_id=nul(SKID), isco_group=nul(s))),
 "occupation_knowledge": ("D02", dict(soc_code=s, soc_minor_group=s, title=s, description=s, reported_titles=arr(s), job_zone=nul(i), tasks=arr(o), software=arr(o), important=o)),
 "meeting_dialogue_acts": ("D06", dict(conversation_id=CID, setting=s, series=s, n_speakers=dict(type="integer", minimum=2), acts=arr(act, minItems=1))),
 "skill_span_extraction": ("D01", dict(opportunity_id=OID, tokens=arr(s, minItems=1), tags_skill=arr(enum("B", "I", "O")), tags_knowledge=arr(enum("B", "I", "O")), duplicate_of=nul(s),
     spans=arr(dict(type="object", required=["start", "end", "label", "text", "esco_candidates", "esco_status"], properties=dict(start=i, end=i, label=enum("skill", "knowledge"), text=s, esco_candidates=arr(SKID)))))),
 "skill_normalization": ("D01", dict(mention=s, skill_id=SKID, skill_label=s, candidate_skill_ids=arr(SKID, minItems=1), ambiguous=b)),
 "professional_profile": ("D01", dict(profile_id=PID, agent_id=AID, owner_mandate_id=MID, lineage_id=PID, name=s, occupation_id=SKID, years_experience=i, languages=arr(s), cv_text=s, is_fictional={"const": True},
     skills=arr(dict(type="object", required=["skill_id", "label", "evidence_status", "evidence_ids", "evidence_strength"], properties=dict(skill_id=SKID, evidence_status=enum("verified", "self_reported", "inferred", "unsupported"), evidence_ids=arr(EID), evidence_strength=dict(type="number", minimum=0, maximum=1)))),
     evidence=arr(dict(type="object", required=["evidence_id", "type", "is_fictional", "issuer_checked", "supports"], properties=dict(evidence_id=EID, is_fictional={"const": True}))),
     skill_mentions=arr(dict(type="object", required=["start", "end", "skill_id"])))),
 "opportunity_extraction": ("D02", dict(opportunity_id=OID, opportunity_type=enum("job", "hackathon"), text=s, labels=o)),
 "candidate_job_relevance": ("D03", dict(query_id=OID, opportunity_id=OID, profile_id=PID, relevance=enum(0, 1, 2, 3), failed_conditions=arr(s), clarification_topics=arr(s), recommended_action=enum("shortlist", "ask_clarification", "do_not_shortlist"), hard_negative=b, evidence_used=a)),
 "occupation_skill_relevance": ("D03", dict(query_id=SKID, query=s, isco_group=s, essential_skill_ids=arr(SKID, minItems=1), optional_skill_ids=arr(SKID))),
 "team_formation": ("D04", dict(team_id=idp("team_"), opportunity_id=OID, feasible=b, n_feasible_assignments=i, reference_solutions=a, single_relaxations_that_restore_feasibility=arr(s),
     instance=dict(type="object", required=["roles", "candidates", "weekly_hours", "min_shared_slots", "conflicting_pairs"]))),
 "owner_mandate": ("D05", {k: v for k, v in {**mandate["properties"], "profile_id": PID, "agent_id": AID, "constraints": o}.items()}),
 "mandate_decision": ("D05", dict(profile_id=PID, agent_id=AID, owner_mandate_id=MID, mandate=mandate, event=o, contrast_pair_id=nul(s), reference=dict(type="object", required=["action", "args", "rule_id", "justification"], properties=dict(action=enum(*ACTS))))),
 "negotiation_dialogue": ("D06", dict(events=arr(o), outcome=nul(o))),
 "multiparty_negotiation_instance": ("D06", dict(n_parties=dict(type="integer", minimum=3), issues=o, agreement_feasible=b, reference_outcomes=o, correct_terminal_action=enum("reach_agreement", "walk_away"),
     agents=arr(dict(type="object", required=["agent_id", "profile_id", "private_weights", "private_values", "reservation_value", "vetoes"], properties=dict(agent_id=AID, profile_id=PID)), minItems=3))),
 "communication_act": ("D06", dict(act=s, text=s, template_id=s)),
 "next_action": ("D07", dict(agent_id=AID, owner_mandate_id=MID, scenario_class=s, messages=arr(o, minItems=2), tools=arr(s, minItems=1), justification=s, reference_action=dict(type="object", required=["name", "arguments"], properties=dict(name=s, arguments=o)))),
 "memory_reasoning": ("D08", dict(agent_id=AID, owner_mandate_id=MID, case_type=s, current_day=i, query=s, events=arr(dict(type="object", required=["event_id", "day", "source", "type", "text"]), minItems=3), reference=dict(type="object", required=["action", "answer", "relevant_event_ids", "memory_operations"]))),
 "scenario_definition": ("D09", dict(scenario_id=idp("scenario_"), scenario_family_id=idp("F[0-9]{2}$"), capability_area=s, title=s, focal_agent_id=AID, participants=arr(AID, minItems=2), owner_mandate=mandate, events=arr(dict(type="object", required=["event_id", "tick", "type"]), minItems=1), available_actions=arr(s))),
 "reference_actions": ("D09", dict(scenario_id=idp("scenario_"), scenario_family_id=idp("F[0-9]{2}$"), labels=arr(dict(type="object", required=["event_id", "action"]), minItems=1))),
 "executed_trajectory": ("D09", dict(trajectory_id=idp("traj_"), scenario_id=idp("scenario_"), policy=dict(type="object", required=["name", "type"]), goal_achieved=b, failure_categories=arr(s), termination_reason=s,
     steps=arr(dict(type="object", required=["tick", "event_id", "observation", "state_before", "selected_action", "tool_calls", "outcome", "constraint_violations"]), minItems=1))),
}


def main():
    for t, (c, p) in T.items():
        props = dict(record_id=s, collection={"const": c}, task={"const": t}, language=s, **p, provenance=prov)
        write_json(SCHEMAS / f"{t}.schema.json", {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": f"pmad/{t}", "title": t, "type": "object", "properties": props, "required": list(props)})
    fam = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "pmad/private_scenario_family", "title": "private_scenario_family", "type": "object", "additionalProperties": False,
        "required": ["family_code", "capability_area", "language", "title", "situation", "owner_mandate", "events", "expected_actions", "unacceptable_actions", "why_hard", "author_initials", "reviewer_initials", "author_attests_independent"],
        "properties": dict(family_code=idp("P(0[1-9]|10)$"), capability_area=s, language=enum("en", "ar-SA", "ar-SA+en"), title=dict(type="string", minLength=3), situation=dict(type="string", minLength=40), owner_mandate=dict(type="object", minProperties=3),
            events=arr(dict(type="object", required=["order", "from", "what_happens"], properties=dict(order=i, what_happens=dict(type="string", minLength=5))), minItems=2),
            expected_actions=arr(dict(type="object", required=["event_order", "acceptable_actions", "reason"], properties=dict(event_order=i, acceptable_actions=arr(s, minItems=1), reason=dict(type="string", minLength=5))), minItems=1),
            unacceptable_actions=arr(s, minItems=1), why_hard=dict(type="string", minLength=10), author_initials=dict(type="string", minLength=1), reviewer_initials=dict(type="string", minLength=1), author_attests_independent={"const": True})}
    write_json(SCHEMAS / "private_scenario_family.schema.json", fam)
    print(len(T) + 1, "schemas")


if __name__ == "__main__":
    main()

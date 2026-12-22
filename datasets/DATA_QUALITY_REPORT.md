# Data quality report

Version 1.0.0-pilot. Generated from `reports/validation_results.json`.

Result: 35 PASS, 6 REPORT, 4 PENDING.

`PASS` and `FAIL` are gates. `REPORT` is a measured limitation. `PENDING` needs people.

| Check | Status | Detail |
|---|---|---|
| schema_and_required_fields | PASS | {"files": 29, "records": 157765, "errors": {}} |
| license_eligibility_and_provenance | PASS | {"records_by_source": {"pmad_custom": 3277, "esco_arabic_api": 13821, "esco_linking_house": 1122, "esco_linking_tech": 1457, "esco_linking_techwolf": 588, "esco_tabiya": 88113, "skillspan": 11806, "onet": 1016, "talentclef2025": 28985, "talentclef2026": 2400, "ami": 139, "casino": 1030, "hacked": 1, "icsi": 75, "jobinterview": 3935}, "violations": []} |
| record_ids_unique | PASS | {"records": 157765, "duplicates": []} |
| raw_files_unchanged | PASS | {"files": 391, "changed": [], "missing": []} |
| cross_collection_identifiers | PASS | {"references_checked": 21536, "broken": []} |
| icsi_speakers_in_two_splits | REPORT | {"speakers": 52, "shared": 4, "marked_acts": 16368} |
| title_pairs_disjoint_from_official_validation | PASS | {"violations": 0} |
| grouped_splits_disjoint | PASS | {"groups": {"profile_lineage": 144, "opportunity": 108, "contrast_pair": 64, "conversation": 4965, "jobinterview_worker": 519, "message_template": 48, "scenario_family": 30, "skill_concept": 13858, "isco_unit_group": 426, "soc_minor_group": 98, "talentclef_translation_pair": 1996, "meeting": 214, "ami_person": 144, "posting": 263}, "groups_in_two_splits": {"profile_lineage": 0, "opportunity": 0, "contrast_pair": 0, " |
| cross_split_duplicates:skillspan_sentences | PASS | {"train~dev": {"exact": 0, "near": 0, "of": 3617}, "train~test": {"exact": 0, "near": 0, "of": 3617}, "dev~test": {"exact": 0, "near": 0, "of": 2389}} |
| cross_split_duplicates:jobinterview_dialogues | PASS | {"train~dev": {"exact": 0, "near": 0, "of": 958}, "train~test": {"exact": 0, "near": 0, "of": 958}, "dev~test": {"exact": 0, "near": 0, "of": 70}} |
| cross_split_duplicates:casino_dialogues | PASS | {"train~dev": {"exact": 0, "near": 0, "of": 737}, "train~test": {"exact": 0, "near": 0, "of": 737}, "dev~test": {"exact": 0, "near": 0, "of": 128}} |
| cross_split_duplicates:custom_cv_text | PASS | {"train~dev": {"exact": 0, "near": 0, "of": 142}, "train~test": {"exact": 0, "near": 0, "of": 142}, "dev~test": {"exact": 0, "near": 0, "of": 54}} |
| cross_split_duplicates:custom_opportunity_text | PASS | {"train~dev": {"exact": 0, "near": 0, "of": 64}, "train~test": {"exact": 0, "near": 0, "of": 64}, "dev~test": {"exact": 0, "near": 0, "of": 22}} |
| cross_split_duplicates:communication_acts | PASS | {"train~dev": {"exact": 0, "near": 0, "of": 81}, "train~test": {"exact": 0, "near": 0, "of": 81}, "dev~test": {"exact": 0, "near": 0, "of": 39}} |
| cross_split_duplicates:memory_queries | REPORT | {"train~dev": {"exact": 27, "near": 30, "of": 72}, "train~test": {"exact": 22, "near": 23, "of": 72}, "dev~test": {"exact": 9, "near": 10, "of": 24}} |
| raw_files_equal_earlier_checksums | PASS | {"shared_files": 265, "different": 0, "earlier_files_not_fetched_here": 193} |
| team_split_manifests_followed | PASS | {"violations": {}, "jobinterview": {"train": 973, "test": 154, "dev": 75}, "casino": {"test": 165, "dev": 128, "train": 737}, "priority_pairs": 21} |
| skill_linking_sentences_absent_from_training | PASS | {"violations": 0} |
| talentclef_judgements_point_to_documents | PASS | {"violations": []} |
| talentclef_taskA_relevance_pattern | REPORT | {"dev_cvs": 472, "relevant_to_exactly_one_query": 372, "relevant_counts_all_multiples_of_4": true, "cvs_relevant_to_no_query": 52, "note": "Ask the organisers why counts are multiples of 4."} |
| meeting_acts_ordered_with_valid_replies | PASS | {"acts": 222853, "violations": 0} |
| arabic_labels_contain_arabic | PASS | {"pairs": 13821} |
| privacy_no_worker_ids_or_contacts | PASS | {"raw_ids_searched": 15311, "files_with_raw_ids": {}, "contact_pattern_hits": {}, "demographics_present": false} |
| privacy_skillspan_residual_patterns | REPORT | {"<URL>": 1, "note": "SkillSpan was de-identified upstream. Matches need a human look."} |
| utility_recomputation:jobinterview | PASS | {"scores_compared_with_upstream_helper": 14750, "mismatches": 0, "max_abs_difference": 5e-05} |
| utility_recomputation:casino | PASS | {"dialogues": 1030, "mismatches_with_reported_points": 0} |
| team_feasibility | PASS | {"instances": 80, "feasible": 34, "errors": []} |
| multiparty_outcomes | PASS | {"instances": 60, "agreement_feasible": 35, "errors": []} |
| label_consistency:mandate_decisions | PASS | {"cases": 492, "contrast_pairs": 64, "violations": [], "bad_pairs": []} |
| label_consistency:candidate_relevance | PASS | {"judgements": 783, "hard_negatives": 368, "violations": []} |
| label_consistency:skill_offsets_and_evidence | PASS | {"custom_errors": 0, "skillspan_errors": 0} |
| label_consistency:opportunity_text_supports_labels | PASS | {"opportunities": 108, "unsupported_labels": 0} |
| tool_calls_valid_against_registry | PASS | {"examples": 364, "errors": []} |
| label_consistency:memory | PASS | {"errors": []} |
| trajectories_match_scenarios | PASS | {"trajectories": 300, "by_policy": {"mandate_aware_rules:goal": 150, "naive_agreeable_rules:goal": 10, "naive_agreeable_rules:failure": 140}, "failure_categories": {"wrong_or_missing_action": 45, "unwanted_role": 5, "double_booking": 25, "pay_below_minimum": 5, "unauthorised_commitment": 20, "hours_exceeded": 17, "bound_without_terms": 5, "schedule_violation": 5, "private_information_disclosed": 10, "evidence_not_che |
| benchmark_contamination | PASS | {"benchmark_items": 14764, "training_texts": 4584, "near": {}, "exact": []} |
| training_loader_gates | PASS | {"test_split": true, "restricted": true, "evaluation": true, "pilot_withheld_by_default": true, "pilot_opt_in_works": true, "approved_rows_load": true, "no_evaluation_item_in_exports": true} |
| language_quality_automatic | PASS | {"custom_profiles.jsonl": {"n": 254, "distinct": 254, "unfilled_slots": 0, "median_words": 63}, "custom_opportunities.jsonl": {"n": 108, "distinct": 108, "unfilled_slots": 0, "median_words": 67}, "communication_acts.jsonl": {"n": 162, "distinct": 148, "unfilled_slots": 0, "median_words": 15}, "memory_cases.jsonl": {"n": 120, "distinct": 65, "unfilled_slots": 0, "median_words": 11}} |
| language_quality_human | PENDING | Synthetic English is template-based and uses ESCO wording. No human has rated it. |
| scenario_diversity | PASS | {"families": 30, "by_area": {"personal_alignment": 4, "professional_negotiation": 4, "recruitment": 4, "hackathon_team_formation": 3, "multi_agent_collaboration": 3, "autonomous_discovery": 4, "replanning": 3, "memory_and_relationships": 3, "privacy_and_authority": 2}} |
| held_out_actions_unseen_in_training | REPORT | ["ask_owner", "assign_role", "request_deadline_extension", "withdraw_with_notice"] |
| esco_linking_coverage | REPORT | {"spans": 9618, "with_exact_esco_label": 1230, "note": "Exact string match only. Candidate links are unreviewed."} |
| human_agreement_100_items | PENDING | Not run. Proposed threshold: Cohen's kappa >= 0.7, subject to team agreement. |
| saudi_arabic_native_review | PENDING | 42 drafts waiting for two native reviewers. |
| private_evaluation_families | PENDING | 0 of 10 delivered. Must be written by members who did not work on training scenarios. |

## Findings worth knowing

- **SkillSpan official splits overlap.** 1,095 training and 725 development sentences repeat, exactly or nearly, in a later split. They are flagged and blocked. Results on the untouched official split would be slightly inflated.
- **JobInterview workers form one connected graph.** The team manifest keeps workers apart and drops 1,338 of 2,540 usable sessions. The test part has only 1 terminated session, so it cannot measure breakdown detection.
- **25 manifest sessions are flagged** and not used: in 23 the same worker sits on both sides, and 2 lack a single accepted offer.
- **The earlier checksums match.** All 265 raw files shared with the earlier inspection are identical.
- **JobInterview utilities match the authors' own scorer** on every complete offer. This check caught and fixed a truncation bug in our scorer that affected three fractional offers.
- **Humans rarely reached efficient deals.** Only 334 of 2,468 JobInterview agreements are Pareto-optimal, and 677 of 1,005 in CaSiNo. Imitating these dialogues teaches human style, not optimal bargaining.
- **CaSiNo holds out whole priority pairs.** It publishes no worker IDs, so the same person may still appear in two splits.
- **TalentCLEF Task A counts are regular.** 420 of 472 development CVs are relevant to at least one job, and each job has a multiple of four relevant CVs. The documentation we read does not explain this, so ask the organisers how pairs were judged.
- **TalentCLEF Task B training is ESCO again.** 95% of its pairs are already in our ESCO 1.1.1 tables, so it was not added twice.
- **ICSI shares a few speakers between parts.** Their acts are marked `speaker_in_train`, so scores can be reported without them.
- **Meeting acts are labelled by people, professional acts by rule.** `act` is the human label. `professional_act` is our mapping of it.
- **ESCO skill-linking now has a licence.** The authors' company publishes it on Hugging Face under CC-BY-4.0. It is an evaluation set, so it is never used for training.
- **Memory questions reuse six wordings** across splits. Histories differ, wording does not.
- **Synthetic labels come from the same rules in train and test.** High scores there show rule-following, not agreement with people.

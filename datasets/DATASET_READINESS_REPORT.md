# Dataset readiness report

Version 1.0.0-pilot. **Overall: usable for pilot experiments. Not ready to support final claims.**

## Gates

| Gate | State |
|---|---|
| Schema, provenance and licence checks | met |
| Grouped splits disjoint | met |
| No cross-split duplicates in human data | met |
| Utilities, team feasibility, label rules | met |
| No benchmark contamination | met |
| 100-item human agreement | NOT met: not started |
| 10 private evaluation families | NOT met: 0 delivered |
| Saudi Arabic native review | NOT met: 0 approved |
| Our own human relevance judgements for recruitment | NOT met |

## Records

| Collection | File | Origin | Records | Usable train | Dev | Test |
|---|---|---|---|---|---|---|
| D01 | custom_profiles | rule_generated_from_model_authored_templates | 254 | 142 | 54 | 58 |
| D01 | esco_arabic_skill_normalization | real_world_taxonomy | 13821 | 10948 | 1368 | 1367 |
| D01 | esco_skill_linking | real_human_data | 3167 | 0 | 471 | 2643 |
| D01 | esco_skill_normalization | real_world_taxonomy | 85107 | 66973 | 8476 | 8415 |
| D01 | skillspan_sentences | real_human_data | 11543 | 3617 | 2389 | 2612 |
| D02 | custom_opportunities | rule_generated_from_model_authored_templates | 108 | 64 | 22 | 22 |
| D02 | onet_occupations | real_world_taxonomy | 1016 | 850 | 123 | 43 |
| D02 | skillspan_postings | real_human_data | 263 | 97 | 28 | 65 |
| D03 | custom_candidate_relevance | rule_generated_from_model_authored_templates | 783 | 517 | 136 | 130 |
| D03 | esco_occupation_skill_relevance | real_world_taxonomy | 3006 | 2326 | 388 | 292 |
| D03 | talentclef2025_title_matching | real_world_taxonomy | 28985 | 27439 | 105 | 0 |
| D03 | talentclef2026_taskA_documents | real_world_derived_synthetic | 1996 | 0 | 964 | 1032 |
| D03 | talentclef2026_taskA_queries | real_world_derived_synthetic | 100 | 0 | 20 | 0 |
| D03 | talentclef2026_taskB_validation | real_world_taxonomy | 304 | 0 | 304 | 0 |
| D04 | team_formation | rule_generated_from_model_authored_templates | 80 | 48 | 16 | 16 |
| D05 | mandate_decisions | rule_generated_from_model_authored_templates | 492 | 304 | 94 | 94 |
| D05 | owner_mandates | rule_generated_from_model_authored_templates | 254 | 142 | 54 | 58 |
| D06 | ami_meetings | real_human_data | 139 | 98 | 21 | 20 |
| D06 | casino | real_human_data | 1030 | 737 | 128 | 165 |
| D06 | communication_acts | model_authored_template | 162 | 81 | 39 | 42 |
| D06 | hacked_hackathon | real_human_data | 1 | 0 | 1 | 0 |
| D06 | icsi_meetings | real_human_data | 75 | 37 | 23 | 15 |
| D06 | jobinterview | real_human_data | 3935 | 958 | 70 | 149 |
| D06 | multiparty_instances | rule_generated_from_model_authored_templates | 60 | 36 | 12 | 12 |
| D07 | next_action | rule_generated_from_model_authored_templates | 364 | 224 | 70 | 70 |
| D08 | memory_cases | rule_generated_from_model_authored_templates | 120 | 72 | 24 | 24 |
| D09 | executed_scripted | executed_agent_trajectory | 300 | 0 | 0 | 0 |
| D09 | reference_actions | rule_generated_from_model_authored_templates | 150 | 100 | 25 | 25 |
| D09 | scenarios | rule_generated_from_model_authored_templates | 150 | 100 | 25 | 25 |

Test rows are never exported for training. `usable` excludes duplicates, defective sessions and ambiguous labels.

## What each part can support today

| Use | State |
|---|---|
| Skill extraction (English) | Ready: expert labels, clean splits |
| Linking skills in text to ESCO | Evaluation only: human links, CC-BY-4.0 |
| Skill normalisation (English and formal Arabic), occupation-skill ranking (English) | Ready: ESCO editor labels, with the licence wording to confirm |
| Meeting dialogue acts, proposals and replies | Ready: human labels from AMI and ICSI |
| Occupational knowledge | Ready: O*NET 31.1, reference or retrieval |
| Job-person ranking | Development evaluation only: TalentCLEF 2026 Task A |
| Two-party dialogue modelling | Ready, as observed human behaviour |
| Candidate ranking, mandate decisions, tool calling, memory, team formation | Pilot only: synthetic, rule or optimiser labels |
| Multi-agent evaluation | Pilot only: scripted baselines were run, no language model |
| Saudi dialect | Blocked |
| Final evaluation | Blocked until the private families arrive |

## Not obtained

| Source | Status | Reason |
|---|---|---|
| ESCO official (en + ar) | needs_account | The bulk download asks for an e-mail address and acceptance of a privacy statement. Labels were obtained through the official API instead (see esco_arabic_api). |
| GAIA | gated | Gated: a team member must log in to Hugging Face and accept the terms. |
| ToolBench full training data | blocked_network_policy | Hosted on drive.google.com / cloud.tsinghua.edu.cn, which are not in this environment's allowed hosts. Not attempted. |
| CraigslistBargain dialogues | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| SADA 2022 | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| MADAR | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| KSU Saudi Arabic corpus | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| Saudi Open Data Portal | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| Djinni recruitment dataset | not_acquired | Licence unresolved, so not downloaded. |
| GitHub project evidence (REST API) | not_acquired |  |
| Saudi Najdi Dialect Conversations | card_only | Not downloaded. Needs a native reviewer to judge a sample, and a rights check. |
| LUB Saudi Arabic Intent | card_only | Not downloaded. Needs a native reviewer to judge a sample, and a rights check. |
| Saudi Dialect Test Samples | card_only | Not downloaded. Needs a native reviewer to judge a sample, and a rights check. |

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
| Human relevance judgements for recruitment | NOT met |

## Records

| Collection | File | Origin | Records | Usable train | Dev | Test |
|---|---|---|---|---|---|---|
| D01 | custom_profiles | rule_generated_from_model_authored_templates | 254 | 142 | 54 | 58 |
| D01 | esco_skill_normalization | real_world_taxonomy | 85107 | 66973 | 8476 | 8415 |
| D01 | skillspan_sentences | real_human_data | 11543 | 3705 | 2449 | 3569 |
| D02 | custom_opportunities | rule_generated_from_model_authored_templates | 108 | 64 | 22 | 22 |
| D02 | skillspan_postings | real_human_data | 263 | 97 | 28 | 65 |
| D03 | custom_candidate_relevance | rule_generated_from_model_authored_templates | 783 | 517 | 136 | 130 |
| D03 | esco_occupation_skill_relevance | real_world_taxonomy | 3006 | 2326 | 388 | 292 |
| D04 | team_formation | rule_generated_from_model_authored_templates | 80 | 48 | 16 | 16 |
| D05 | mandate_decisions | rule_generated_from_model_authored_templates | 492 | 304 | 94 | 94 |
| D05 | owner_mandates | rule_generated_from_model_authored_templates | 254 | 142 | 54 | 58 |
| D06 | casino | real_human_data | 1030 | 900 | 30 | 100 |
| D06 | communication_acts | model_authored_template | 162 | 81 | 39 | 42 |
| D06 | jobinterview | real_human_data | 3935 | 1651 | 150 | 204 |
| D06 | multiparty_instances | rule_generated_from_model_authored_templates | 60 | 36 | 12 | 12 |
| D07 | next_action | rule_generated_from_model_authored_templates | 364 | 224 | 70 | 70 |
| D08 | memory_cases | rule_generated_from_model_authored_templates | 120 | 72 | 24 | 24 |
| D09 | executed_scripted | executed_agent_trajectory | 240 | 0 | 0 | 0 |
| D09 | reference_actions | rule_generated_from_model_authored_templates | 120 | 80 | 20 | 20 |
| D09 | scenarios | rule_generated_from_model_authored_templates | 120 | 80 | 20 | 20 |

Test rows are never exported for training. `usable` excludes duplicates, defective sessions and ambiguous labels.

## What each part can support today

| Use | State |
|---|---|
| Skill extraction (English) | Ready: expert labels, clean splits |
| Skill normalisation and occupation-skill ranking (English) | Ready: ESCO editor labels, with the licence wording to confirm |
| Two-party dialogue modelling | Ready, as observed human behaviour |
| Candidate ranking, mandate decisions, tool calling, memory, team formation | Pilot only: synthetic, rule or optimiser labels |
| Multi-agent evaluation | Pilot only: scripted baselines were run, no language model |
| Saudi Arabic | Blocked |
| Final evaluation | Blocked until the private families arrive |

## Not obtained

| Source | Status | Reason |
|---|---|---|
| TalentCLEF 2026 | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| TalentCLEF 2025 | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| ESCO official (en + ar) | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| O*NET database | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| SOTOPIA dataset | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| GAIA | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| ToolBench full training data | blocked_network_policy | Hosted on drive.google.com / cloud.tsinghua.edu.cn, which are not in this environment's allowed hosts. Not attempted. |
| CraigslistBargain dialogues | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| HACKED hackathon collaboration | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| AMI Meeting Corpus manual annotations | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| ICSI Meeting Corpus annotations | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| Saudilang Code-Switch Corpus | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| SADA 2022 | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| MADAR | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| KSU Saudi Arabic corpus | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| Saudi Open Data Portal | blocked_network_policy | Host refused by this environment's egress proxy (HTTP 403 on CONNECT, 2026-12-21). |
| Djinni recruitment dataset | not_acquired | Licence unresolved, so not downloaded. |
| GitHub project evidence (REST API) | not_acquired |  |

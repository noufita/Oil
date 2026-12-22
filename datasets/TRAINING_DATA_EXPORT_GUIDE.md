# Training data export guide

Exports live in `exports/`, one format per task. Counts: `exports/export_statistics.json`.

```python
import sys; sys.path.insert(0, "scripts/export")
from loader import load

rows = load("skill_extraction", "skillspan_bio", "train")             # human or taxonomy data
rows = load("central_llm_sft", "chat", "train", include_pilot=True)   # synthetic rows: opt in
```

The loader refuses test data, restricted data and benchmarks. Synthetic rows stay out unless you ask, because no person has reviewed them.

| Task | Files | Row format | Metric |
|---|---|---|---|
| Skill extraction | `skillspan_bio`, `custom_cv_offsets` | tokens + two BIO layers; text + character offsets | strict span F1 |
| Skill linking | `esco_skill_linking` (dev only) | sentence, span, ESCO ID or none | accuracy@1, false links |
| Skill normalisation | `esco_normalization`, `esco_normalization_arabic` | mention to ESCO ID | accuracy@1, MRR |
| Opportunity extraction | `custom_structured`, `skillspan_posting_skills` | text to JSON | field accuracy, set F1 |
| Recruitment ranking | `custom.*` (queries, corpus, qrels, pairs), `esco_occupation_skill`, `talentclef2025_job_titles`; dev only: `talentclef2026_*` | TREC qrels, pairs | nDCG, MAP |
| Dialogue acts and replies | `dialogue_act_classification/ami`, `icsi` | one act per row, with speaker, text and link to the act it answers | macro F1 |
| Negotiation action prediction | `observed_next_act` | role, private utilities, last 8 events, next act | macro F1 |
| Agent action selection | `mandate_and_scenarios` | mandate, event, history, action | accuracy, pair consistency |
| Central LLM fine-tuning | `chat` | chat messages with tool calls | per-task metrics |
| Multi-agent evaluation | `multi_agent_evaluation/` | scenarios, separate answer key | not for training |

## Revision 1.1: use these files

The V1 files are unchanged. The loader warns when a corrected version exists. Counts: `exports/export_statistics_v1_1.json`. Check: `reports/export_audit_v1_1.json`.

| File | Why it exists |
|---|---|
| `observed_next_act_v1_1` | Acceptance comes after all messages. 338 of 907 JobInterview training deals had it too early. The real moment is not recorded, so this is an assumption. Dev inputs also seen in training are gone. |
| `offer_response_v1_1`, `breakdown_v1_1` | Smaller tasks where rejection and failed negotiations are visible. Weights: `exports/class_weights_v1_1.json` |
| `icsi_speaker_disjoint` (dev) | No speaker from training |
| `mandate_and_scenarios_v1_1` | The field `instructs_agent` gave the answer away and is removed |

CaSiNo cannot be repaired this way: 114 of 128 dev dialogues include a person from training. Those rows have `person_overlap: true`. Report scores with and without them.

## Things that will bite you

- **Negotiation labels are observed, not optimal.** 80% of training labels are `message`, and `walk_away` has 16 examples. Use macro F1 and class weights. The JobInterview `accept` act is derived from the accepted flag on the offer.
- **Dialogue acts:** AMI and ICSI use different label sets. Train one head per corpus, or use `professional_act`, our rule-made mapping of both. For ICSI, also report scores without rows where `speaker_in_train` is true. Rebuild context by sorting on `conversation_id` and `i`.
- **TalentCLEF is for model selection, not training.** Do not tune on it repeatedly and then report it as a final result.
- **Keep the two skill-span sources apart.** SkillSpan marks spans in real sentences. Custom CVs contain exact ESCO labels, which is much easier.
- **Ranking:** documents missing from `qrels` are unjudged, not irrelevant. In ESCO, skills not listed are also unjudged. Drop the mandate-hours field only if you also remove the hours condition from the labels.
- **Action selection:** four actions occur only in held-out families (`ask_owner`, `assign_role`, `request_deadline_extension`, `withdraw_with_notice`). A closed-set classifier cannot predict them. Use a generative or option-scoring model, or report them separately.
- **Chat template:** render `messages` and `tools` with your model's own template. Tool-call arguments are JSON strings.
- **Mixing tasks:** ESCO pairs outnumber everything else by far. Sample per task, not per row.

## Suggested first experiments

1. Zero-shot baselines on every dev suite, before any training.
2. Skill extraction on SkillSpan at 10, 25, 50 and 100% of training data. This gives the first honest learning curve.
3. A small LoRA run on the 664 chat rows, to test format and rule-following only.
4. Add data only where the curve is still rising *and* the errors come from missing coverage.

Token estimate per file: `approx_tokens_uncompressed` in `DATASET_STATISTICS.json` (characters / 4, including metadata, so an upper bound). No training was run, so no GPU-time figure is given.

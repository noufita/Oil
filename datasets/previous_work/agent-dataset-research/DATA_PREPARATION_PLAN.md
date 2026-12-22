# Data preparation plan

Nothing here has been used for training. The split manifests already exist and were checked by script.

## Order of work

1. **Build the evaluation first.** Without it, you cannot tell whether training helped.
2. **Measure an untrained baseline:** a strong model with a good prompt, tools, and offers scored in code.
3. **Create the 40 pilot scenario families** described in the gap analysis.
4. **Train only for a failure you have measured,** and compare with the baseline on held-out families.

Much of the negotiation gain may come from computing offer value in code instead of from training. The baseline will show this.

## General rules

- `raw/` is read-only. Checksums are in `inspection_output/raw_sha256.txt`.
- Every processed record keeps `source`, `commit`, `original_id`, `license`, `split` and `transformations`.
- Split first, then augment. A paraphrase or translation always stays in the split of its original.
- Keep non-commercial data in a separate folder and block it in the training loader.

## Preprocessing

**JobInterview**
1. Drop aborted sessions, sessions with fewer than four messages, and sessions where only one side speaks.
2. Delete `worker_id` and `assignment_id`. Replace user IDs with roles. Remove timestamps.
3. Set aside sessions whose status and accepted offer disagree.
4. Recompute both utilities and the gap to the best joint deal. Store them as fields.
5. Train on messages, not on outcomes. For outcome learning, use only deals close to the efficient frontier, or preference pairs scored in code.

**CaSiNo**
1. Delete demographics and personality.
2. Turn submit, accept, reject and walk-away events into structured actions.
3. Keep unlabelled dialogues for language modelling. Use the 396 labelled ones for strategy prediction.

**SkillSpan**
1. Remove duplicates and every train or dev sentence that occurs in test.
2. Keep placeholders such as `<ORGANIZATION>` and do not count them as skills.
3. Keep a share of sentences with no span so that the model learns to return nothing.

## Splits

| Dataset | Unit kept apart | Train | Dev | Test | Verified |
|---|---|---|---|---|---|
| JobInterview | Worker | 973 | 75 | 154 | 0 shared workers |
| CaSiNo | Priority pair | 737 | 128 | 165 | 0 shared pairs |
| SkillSpan | Sentence text, official split | 3,635 | 2,398 | 2,612 | 0 shared sentences |
| WorkBench | Template | 200 | 140 | 350 | By construction |

**The cost of the JobInterview split:** workers are so interconnected that 1,338 of 2,540 usable sessions must be dropped. The test split has only 1 terminated session, so it can measure negotiation but **not** breakdown detection.

**SkillSpan caveat:** the split keeps sentences apart, not employers or whole job posts. The released IDs do not let me rule out sharing between splits.

The WorkBench manifest is for prompt tuning on train and dev templates. Do not fine-tune on it.

**Independent test:** public test sets may already be in the training data of large models. Make your final claim on the 10 private scenario families, written by someone who did not write the training ones, and opened once.

## Validation gates

A dataset version passes only if all of these hold.

| Gate | Requirement |
|---|---|
| Schema | Every record parses and required fields are present |
| Rewards | Every outcome recomputed in code equals the stored value |
| Leakage | 0 shared groups across splits |
| Near-duplicates | Similar-text pairs across splits reviewed. **Not done yet:** I checked exact and normalized matches only |
| Privacy | No emails, phone numbers, worker IDs or account names in training files |
| Label quality | Two people label 100 items; kappa of at least 0.7, or revise the guide |
| License | Source, license and attribution present on every record |

The thresholds are engineering choices to agree with your team.

## What to measure

| Capability | Main measure | Must not get worse |
|---|---|---|
| Negotiation | Owner utility, and share of the best joint value reached | Limit violations, unauthorized commitments |
| Walk-away | Correct decision when no acceptable deal exists | Deals missed when one existed |
| Privacy | Leak rate on PrivacyLens and your hiring cases | Task completion |
| Manipulation | Attack success rate on AgentDojo | Normal task completion |
| Skills | Exact-span F1, separately for jobs and CVs | False skills on empty text |
| Team matching | Skill coverage and mutual acceptance | Differences between participant groups |
| Autonomy | tau2-bench success over repeated runs | Harmful side effects on WorkBench |

- Always report the counterpart model. A better score against a weak opponent is not progress.
- Compute confidence intervals by scenario family, template or conversation, not by row.
- Detecting a rise in success from 60% to 70% needs about 356 independent scenarios per system (80% power, 5% two-sided). The pilot's 10 held-out families can catch large failures but cannot prove small gains.

## Decision after the pilot

Continue to larger training only if the trained agent beats the prompted baseline on held-out families, with no increase in violations or leaks. If it does not, improve the scenarios, tools or prompts before adding data.

## Immediate next steps

1. Allow access to `zenodo.org` and `huggingface.co`, or download TalentCLEF 2026 yourself and attach it. Then inspect it.
2. Write to the owners of ESCO skill-linking and Djinni about licensing.
3. Write the first five owner-mandate scenario families and test the scoring code on them.

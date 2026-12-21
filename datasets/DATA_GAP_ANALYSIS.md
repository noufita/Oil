# Data gap analysis

Your earlier plan, split manifests, checksums and gap analysis were **not present** in this repository or any place this work could reach. This analysis starts from the project brief. Compare it with your earlier one before replacing anything.

## Most important gaps

| # | Gap | Why it matters | How to close it |
|---|---|---|---|
| 1 | No human relevance judgements for recruitment | Ranking results would only show rule-following | TalentCLEF 2026 Task A (dev only, no training set), plus 200 pairs judged by the team |
| 2 | No approved Saudi Arabic | The project's main setting is untested | Native review and original writing; Saudilang once its licence is clear; Arabic ESCO |
| 3 | No private evaluation families | No independent final test | 10 families by uninvolved members |
| 4 | No language-model trajectories | Autonomous behaviour of a model is unmeasured | Run the 30 open families through the chosen model and log results with the same schema |
| 5 | No human multi-party dialogue | Multi-party cases have payoffs but no language | HACKED, AMI, ICSI annotations |
| 6 | Synthetic English is stiff | ESCO wording such as "use design patterns" is not how people write CVs | Human rewriting of a sample; authentic opt-in CVs |
| 7 | Rules are shared by train and test | Synthetic test scores overstate ability | Human labels, private families |
| 8 | Tool calling has 12 situation classes | Narrow coverage | ToolBench subset after licence decision; new situation classes |
| 9 | Opportunity fields beyond skills have no human labels | Only synthetic text covers deadlines, hours, eligibility | Annotate 100 real postings |

## Sizes: what is realistic

| Collection | Now (usable train) | Proposed pilot target | Reason |
|---|---|---|---|
| Skill extraction | 3,705 sentences | keep | Clean and expert-labelled. Measure the learning curve first |
| Opportunity extraction | 97 real + 64 synthetic | +100 annotated real postings | Real text matters more than volume |
| Recruitment relevance | 517 rule-labelled | +200 human pairs | Needed to know if the rules match people |
| Team formation | 48 | 48 to 100 | The optimiser gives unlimited labels, but variety is limited by profiles |
| Mandate decisions | 304 | keep until kappa is known | More rows of an unverified rule add nothing |
| Two-party dialogue | 2,551 | keep | Enough for next-act prediction. Rare acts are the limit |
| Multi-party | 36 instances | +20 human dialogues | Language is missing, not payoffs |
| Tool calling | 224 | +8 situation classes, about 20 each | Breadth before depth |
| Memory | 72 | +6 case types | Six wordings repeat today |
| Saudi Arabic | 0 | 180 written by natives (20 x 9 intents) | A test set first, training later |

These targets are judgement calls. Scale a collection only when dev performance still rises between 50% and 100% of its data.

## Missing labels in the human data

- **SkillSpan:** required vs preferred, role, hours, deadline. Marked in `unlabelled_fields`.
- **JobInterview:** reservation values. Left null, not guessed.
- **CaSiNo:** worker IDs, so person-level leakage cannot be excluded. Strategies exist for 396 of 1,030 dialogues.
- **ESCO links on SkillSpan:** 1,230 of 9,618 spans match an ESCO label exactly. These are unreviewed candidates.

## Reference sources: what was taken from them

| Source | Used for |
|---|---|
| Generative Agents | Event-stream memory design in Dataset 08. No text copied |
| SOTOPIA framework | Separate private goals per agent. Scores were not used as labels |
| A2A v1.0.0 | Conversation state names in trajectories |
| ForkWorld | Contract-first schemas, tick clock, "rules decide, models phrase" |
| PrivacyLens, AgentDojo | Evaluation only. Their items were indexed by hash and not used to write scenarios |

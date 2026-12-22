# Data gap analysis

The earlier gap analysis is kept in `previous_work/`. Its gaps 1 to 5 still stand. This file updates them after the V1 build.

## Most important gaps

| # | Gap | Why it matters | How to close it |
|---|---|---|---|
| 1 | No candidate-job training labels made by people | Rankers trained here learn our rules. TalentCLEF Task A gives a public development test, but no training set | 200 pairs judged by the team |
| 2 | No approved Saudi dialect | The project's main setting is untested. Arabic ESCO labels are formal Arabic only | Native review and original writing; Saudilang once its licence is clear; review a sample of the three public candidates below |
| 3 | No private evaluation families | No independent final test | 10 families by uninvolved members |
| 4 | No language-model trajectories | Autonomous behaviour of a model is unmeasured | Run the 30 open families through the chosen model and log results with the same schema |
| 5 | No human multi-party *negotiation* | Meetings have language but no payoffs, and our instances have payoffs but no language | Role-play sessions: 20 of our instances played by volunteers |
| 6 | Synthetic English is stiff | ESCO wording such as "use design patterns" is not how people write CVs | Human rewriting of a sample; authentic opt-in CVs |
| 7 | Rules are shared by train and test | Synthetic test scores overstate ability | Human labels, private families |
| 8 | Tool calling has 12 situation classes | Narrow coverage | ToolBench subset after licence decision; new situation classes |
| 9 | Opportunity fields beyond skills have no human labels | Only synthetic text covers deadlines, hours, eligibility | Annotate 100 real postings |
| 10 | Few hiring-privacy cases and dishonest counterparts | The earlier plan asked for 60-100 hiring-privacy cases. PrivacyLens has 27 | Team writes them in the PrivacyLens format: salary, reason for leaving, other offers, references |
| 11 | No consented hackathon outcomes | Team quality cannot be measured | Volunteers from one or two events, with opt-in consent, as the earlier plan describes |

## Sizes: what is realistic

| Collection | Now (usable train) | Proposed pilot target | Reason |
|---|---|---|---|
| Skill extraction | 3,617 sentences | keep | Clean and expert-labelled. Measure the learning curve first |
| Opportunity extraction | 97 real + 64 synthetic | +100 annotated real postings | Real text matters more than volume |
| Recruitment relevance | 517 rule-labelled | +200 human pairs | Needed to know if the rules match people |
| Team formation | 48 | 48 to 100 | The optimiser gives unlimited labels, but variety is limited by profiles |
| Mandate decisions | 304 | keep until kappa is known | More rows of an unverified rule add nothing |
| Two-party dialogue | 1,695 | keep | Enough for next-act prediction. Rare acts are the limit |
| Multi-party | 36 instances, 135 human meetings | +20 role-played negotiations | No source has both payoffs and language |
| Tool calling | 224 | +8 situation classes, about 20 each | Breadth before depth |
| Memory | 72 | +6 case types | Six wordings repeat today |
| Saudi Arabic | 0 | 180 written by natives (20 x 9 intents) | A test set first, training later |

These targets are judgement calls. Scale a collection only when dev performance still rises between 50% and 100% of its data.

## Public Saudi Arabic candidates (found, not used)

| Dataset | Licence on card | Why it is not approved |
|---|---|---|
| [Saudi Najdi Dialect Conversations](https://huggingface.co/datasets/HeshamHaroon/saudi-dialect-conversations) | Apache-2.0 | Written by GPT-4o and checked by a classifier, with no native review stated |
| [LUB Saudi Arabic Intent](https://huggingface.co/datasets/NABA-AI/LUB-Saudi-Arabic-Intent) | CC-BY-4.0 | Fully synthetic. Its intent labels are the closest match to ours |
| [Saudi Dialect Test Samples](https://huggingface.co/datasets/Omartificial-Intelligence-Space/saudi-dialect-test-samples) | Apache-2.0 | Partly social media, with no original rights named |

Next step: a native reviewer rates 50 rows of each. LUB first.

## Missing labels in the human data

- **TalentCLEF Task A:** labels for the 40 test jobs are not released. Spanish text is translated.
- **ICSI:** replies are not linked to the act they answer. AMI has these links.
- **HACKED:** 243 of 906 segments carry theme codes. There are no dialogue acts.
- **SkillSpan:** required vs preferred, role, hours, deadline. Marked in `unlabelled_fields`.
- **JobInterview:** reservation values. Left null, not guessed.
- **CaSiNo:** worker IDs, so person-level leakage cannot be excluded. Strategies exist for 396 of 1,030 dialogues.
- **ESCO links on SkillSpan:** 1,230 of 9,618 spans match an ESCO label exactly. These are unreviewed candidates.

## Reference sources: what was taken from them

| Source | Used for |
|---|---|
| Generative Agents | Event-stream memory design in Dataset 08. No text copied |
| SOTOPIA | Separate private goals per agent. 90 scenario descriptions kept as reference. Episodes and scores were not used |
| O*NET 31.1 | Occupational knowledge in Dataset 02. The custom profiles were built from ESCO before O*NET arrived |
| A2A v1.0.0 | Conversation state names in trajectories |
| ForkWorld | Contract-first schemas, tick clock, "rules decide, models phrase" |
| PrivacyLens, AgentDojo | Evaluation only. Their items were indexed by hash and not used to write scenarios |

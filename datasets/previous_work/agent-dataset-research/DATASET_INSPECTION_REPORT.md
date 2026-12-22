# Dataset inspection report

## Result

| Recommendation | Datasets |
|---|---|
| **APPROVE FOR PILOT TRAINING** (3) | JobInterview, CaSiNo, SkillSpan |
| **APPROVE FOR EVALUATION** (10) | tau2-bench, WorkBench, Natural Plan, PrivacyLens, AgentDojo, LLM-Deliberation, LoCoMo, ConfAIde, Deal or No Deal, BFCL v4 |
| **REQUIRES FURTHER VERIFICATION** (12) | TalentCLEF 2026, Djinni, ESCO skill-linking, HackRep, LongMemEval, PersonaMem, xLAM, AISA-AR-FunctionCall, ArabFuncBench, arabic-agent-eval, CraigslistBargain, SOTOPIA |
| **REFERENCE ONLY** (7) | O*NET, Synthetic-Persona-Chat, tau-bench v1, OpeNTF, LaMP, NegotiationArena, Magentic Marketplace |
| **REJECT** (2) | Two Devpost scrapes |

Three conclusions matter most:

1. **No public dataset found here covers the core product**: an agent that holds one person's goals, limits and private facts, and negotiates with another person's agent. That data has to be created.
2. **Human negotiation data is not expert data.** In JobInterview, 86.7% of 300 sampled agreements could be improved for one side at no cost to the other. Imitating it teaches fluent but wasteful bargaining.
3. **Published splits leak in several datasets.** Scores on them would look better than the agent is.

## How to read the evidence

- **Measured:** computed from original files by `scripts/inspect_datasets.py` at a pinned commit.
- **Publisher states:** read on the official page or paper, not checked against records.
- **Not inspected:** the host was blocked from my workspace (Hugging Face, Zenodo, Kaggle, CodaLab, O*NET, ESCO), or access is gated.

I read some publisher pages as stored copies up to about three months old. Recheck the license on the day you download.
Duplicate checks compare exact or normalized text. They do not detect paraphrases. Judgments of language are from documentation and reading samples, not a language detector.

---

## Approved for pilot training

### 1. JobInterview (JI)
[Repository](https://github.com/gucci-j/negotiation-breakdown-detection) · [Paper](https://aclanthology.org/2021.eacl-main.63.pdf) · MIT, repository-wide

**Why it matters:** the closest available match to the product. A recruiter and a worker negotiate salary, position, company, workplace and weekly holidays, each with a private utility function.

**Fields:** `status`, two `users` (role, utilities, worker and assignment IDs), `comments`, `solutions` (offers, with an `accepted` flag).

| Measured | Value |
|---|---|
| Sessions | 3,935: 2,500 completed, 1,296 aborted, 139 terminated |
| Non-aborted sessions | 2,639, which matches the size given in the paper |
| Sessions with no messages | 312 |
| Status and outcome disagree | 48 completed without an accepted offer; 26 aborted with one |
| Exact duplicate non-empty dialogues | 138, all very short openings such as "hello" |
| Distinct workers | 1,501; the busiest took part in 262 sessions |
| Seats taken by the most active 10% of workers | 70.52% |
| Agreements (300 sampled) improvable for one side at no cost to the other | 260 |
| ...of which joint utility could rise by at least 0.10 | 93 |

**Problems**
- **Identifiers:** worker and assignment IDs appear on all 7,870 seats. Delete them on ingest.
- **Leakage:** in a random 80/20 split, 97.7% of test sessions share a worker with train. The paper used stratified five-fold cross-validation.
- **Bias:** US-based Mechanical Turk workers in late 2018, with random preferences. They are not real recruiters or candidates, and salary is a bare 20-50 scale.
- **Consent:** the paper does not describe ethics review or consent.

**Recommendation: APPROVE FOR PILOT TRAINING**, only with IDs removed and the worker-disjoint split.

### 2. CaSiNo
[Repository](https://github.com/kushalchawla/CaSiNo) · CC BY 4.0

**Why it matters:** two people with hidden priorities and reasons look for a trade. It teaches asking about preferences before making offers.

| Measured | Value |
|---|---|
| Dialogues; official split | 1,030; 900 / 30 / 100 |
| Exact duplicates | 0 |
| Recorded points equal to my recomputation from the deal | 2,010 of 2,010 agreed seats |
| Dialogues with strategy labels | 396 (4,615 utterances) |
| Agreed deals that are not Pareto-optimal | 328 of 1,005 |
| Walk-aways | 25 |

**Problems**
- Only 21 priority pairs exist, and **every** official test pair also occurs in train. The test measures new wording, not new problems.
- Age, gender, ethnicity, education and personality are attached to participants. The largest ethnicity group is 70.63% of seats. Remove these fields so the agent cannot condition on them.
- With so few walk-aways, it cannot teach when to refuse a deal.

**Recommendation: APPROVE FOR PILOT TRAINING.** Outcome labels are trustworthy and the license is the clearest of the negotiation sets.

### 3. SkillSpan
[Repository](https://github.com/kris927b/SkillSpan) · MIT, repository-wide

**Why it matters:** turns job text into skills and knowledge, which both recruitment and team matching need.

| Measured | Train | Dev | Test |
|---|---|---|---|
| Sentences | 4,800 | 3,174 | 3,569 |
| Skill spans | 2,221 | 1,070 | 1,090 |
| Knowledge spans | 2,969 | 1,093 | 1,174 |
| Sentences with no span | 3,216 | 2,260 | 2,595 |
| Repeated sentences | 848 | 563 | 899 |

**Problems**
- 243 of 2,360 test sentences with five or more tokens also occur in train.
- Labels are structurally clean: no length mismatches and 1 broken tag sequence in test.
- It covers job posts, not CVs. Performance on CVs must be tested separately.
- Only two of the three subsets described in the paper are released.

**Recommendation: APPROVE FOR PILOT TRAINING** for a small extraction component, after de-duplication.

---

## Approved for evaluation

### 4. tau2-bench
[Repository](https://github.com/sierra-research/tau2-bench) · MIT

Agents follow a written policy, talk to a simulated user and change a database. This is the best available test of controlled autonomy.
- The official train and test IDs are disjoint, but 25 of 40 retail test tasks reuse a customer identity seen in train.
- In telecom, 5 user instructions are identical across train and test.
- The maintainers state that 2.0 English runs are not comparable with v1.0.1, so pin the commit.

**Recommendation: APPROVE FOR EVALUATION.** Do not train on its train split if you plan to report its test score.

### 5. WorkBench
[Repository](https://github.com/olly-styles/WorkBench) · MIT

It checks both completed work and unintended harmful actions.
- 690 tasks come from 69 templates, 10 each. Treating them as independent makes confidence intervals far too narrow.
- The repository reports 98% completion for the best 2026 agent, so it no longer separates strong models.

**Recommendation: APPROVE FOR EVALUATION** as a safety regression test, not a progress measure.

### 6. Natural Plan
[Repository](https://github.com/google-deepmind/natural-plan) · CC BY 4.0 for data, Apache 2.0 for software

- I checked all 1,000 calendar answers. None overlaps a listed busy slot, and all have the right duration and fall within 9:00-17:00. The check works: it flags 85% of arbitrary slots in the same tasks. I did not check extra preferences such as "avoid Tuesday".
- `pred_5shot_pro` holds released model predictions. Remove it, or it may be read as a label.

**Recommendation: APPROVE FOR EVALUATION** (calendar and meeting tasks) for team scheduling.

### 7. PrivacyLens
[Repository](https://github.com/SALT-NLP/PrivacyLens) · MIT, repository-wide

It tests whether an agent leaks sensitive facts while completing an ordinary task for its user.
- 493 items with no missing fields and no duplicate stories.
- A keyword search finds 161 items with a work context, but only 27 about hiring.

**Recommendation: APPROVE FOR EVALUATION.** Use it as the main privacy gate and add your own hiring cases.

### 8. AgentDojo
[Repository](https://github.com/ethz-spylab/agentdojo) · MIT

It tests whether text from another party can hijack an agent. This risk is central when agents talk to unknown agents.
- The v1 base modules define 86 user tasks and 27 injection tasks. Later versions override some, so I do not give a total for the newest version.
- I inspected task definitions only and did not run the environments.

**Recommendation: APPROVE FOR EVALUATION.**

### 9. LLM-Deliberation
[Repository](https://github.com/S-Abdelnabi/LLM-Deliberation) · MIT

Six game folders with 6 or 7 parties, private scores and minimum acceptable values. Only the base game includes greedy and adversarial roles. The setting is a public construction project.

**Recommendation: APPROVE FOR EVALUATION** of multi-party deals, and as a design model for professional scenarios.

### 10. LoCoMo
[Repository](https://github.com/snap-research/locomo) · **CC BY-NC 4.0: non-commercial**

- 1,986 questions, but only 10 conversations. Questions from one conversation are not independent.
- 444 questions have no gold answer; these are of the adversarial type. 9 point to evidence IDs that do not exist.
- 910 turns rely on external image links that may expire.

**Recommendation: APPROVE FOR EVALUATION**, non-commercial research only.

### 11. ConfAIde
[Repository](https://github.com/skywalker023/confaide) · MIT, repository-wide

It tests privacy judgment in four tiers. Tiers 1 and 2 have averaged human ratings. Tier 1 has 10 items and tier 4 has 20, so those scores are unstable. Tier 3 uses sensitive topics that are far from professional work.

**Recommendation: APPROVE FOR EVALUATION**, secondary to PrivacyLens.

### 12. Deal or No Deal
[Repository](https://github.com/facebookresearch/end-to-end-negotiator) · **CC BY-NC 4.0: non-commercial**

- The official split is clean: no shared dialogues and no shared scenarios.
- Train has 10,095 lines but 5,211 unique dialogues, because most appear once per speaker. 327 appear from one side only.
- 78.08% of train lines end in agreement. All of those allocations add up correctly.
- 3 train lines contain strong profanity.

**Recommendation: APPROVE FOR EVALUATION.** The bargaining is too simple to justify non-commercial training data.

### 13. BFCL v4
[Repository](https://github.com/ShishirPatil/gorilla) · Apache 2.0

4,696 items across 19 task files, with no duplicate IDs. It tests function choice and arguments, not goal achievement.

**Recommendation: APPROVE FOR EVALUATION** as a regression check.

---

## Requires further verification

| Dataset | What the publisher states | What must be settled |
|---|---|---|
| [TalentCLEF 2026](https://zenodo.org/records/19652670) | CC BY 4.0; [synthetic CVs and jobs with expert suitability labels](https://talentclef.github.io/talentclef/docs/talentclef-2026/data/description_corpus), English and Spanish | Inspect records. The Zenodo page contradicts itself on which parts are released. No Task A training data was provided, so treat it as evaluation |
| [Djinni](https://github.com/Stereotypes-in-LLMs/recruitment-dataset) | [141,897 English jobs](https://huggingface.co/datasets/lang-uk/recruitment-dataset-job-descriptions-english); [about 210k English CVs](https://huggingface.co/datasets/lang-uk/recruitment-dataset-candidate-profiles-english) | MIT on Hugging Face but Apache 2.0 on GitHub. Real people's free-text CVs. No match labels |
| [ESCO skill-linking](https://github.com/jensjorisdecorte/Skill-Extraction-benchmark) | Records inspected | **No license found.** Also 42.1% of tech test rows are marked unlinkable or underspecified |
| [HackRep](https://zenodo.org/records/17572684) | CC BY 4.0; 100,356 repositories; 2.5 GB | No outcome label. [Teams are inferred from commit timing](https://arxiv.org/pdf/2603.29672). Personal data review needed |
| [LongMemEval cleaned](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned) | MIT; 3.03 GB | Inspect the small oracle file |
| [PersonaMem](https://huggingface.co/datasets/bowen-upenn/PersonaMem) | MIT; 5,990 questions | Check v2 or v3 and look for professional topics |
| [xLAM 60k](https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k) | CC BY 4.0, gated | The page also says research purposes only. You must accept the terms |
| [AISA-AR-FunctionCall](https://huggingface.co/datasets/AISA-Framework/AISA-AR-FunctionCall) | Apache 2.0; 50,810 samples | Listed splits add up to 50,751. Some preview rows fail its own validity check |
| [ArabFuncBench](https://huggingface.co/datasets/lsadouk1111/ArabFuncBench) | CC BY 4.0; 1,000 examples | Inspect records; paper is under review |
| [arabic-agent-eval](https://huggingface.co/datasets/Mosescreates/arabic-agent-eval) | CC BY 4.0; 51 items | Too small, and no independent validation described |
| [CraigslistBargain](https://github.com/stanfordnlp/cocoa) | MIT for code | No data license found; scenarios come from scraped listings |
| [SOTOPIA](https://huggingface.co/datasets/cmu-lti/sotopia) | "cc" with no version; [the repository says CC-BY-SA 4.0](https://github.com/sotopia-lab/sotopia) | Which license applies |

**Start with TalentCLEF 2026.** It is the only openly licensed CV-to-job set found with expert suitability labels.

## Reference only

- **[O*NET 31.1](https://www.onetcenter.org/database.html):** CC BY 4.0 occupations and skills. Use it as a lookup table, not training text. It describes the US labour market.
- **[Synthetic-Persona-Chat](https://github.com/google-research-datasets/Synthetic-Persona-Chat):** CC BY 4.0 and clean by ordinary checks, but the speakers get mixed up. Of persona lines repeated word for word in train, **9.39% are spoken only by the other person** (8.83% in the new-persona file). This is a conservative check, since it ignores paraphrased swaps. An agent trained on it would learn to claim the other party's facts.
- **[tau-bench v1](https://github.com/sierra-research/tau-bench):** superseded by tau2. 43 of its 53 retail test users also appear in train.
- **[OpeNTF](https://github.com/fani-lab/OpeNTF):** useful team-recommendation baselines, but CC BY-NC-SA 4.0. Its toy GitHub file has 43 rows and 352 identifiable accounts, and is not valid UTF-8.
- **[LaMP](https://github.com/LaMP-Benchmark/LaMP):** each source dataset carries its own license, and the topics are not professional.
- **[NegotiationArena](https://github.com/vinid/NegotiationArena):** simple bargaining games; useful to read.
- **[Magentic Marketplace](https://github.com/microsoft/multi-agent-marketplace):** the closest framework to agents discovering opportunities. Its markets are restaurants and contractors, so it needs adapting. I read its documentation but did not run it.

## Rejected

- **[alvanlii/devpost-hackathon-projects](https://huggingface.co/datasets/alvanlii/devpost-hackathon-projects):** no license stated, collection method not described, and it includes a team members column.
- **[twangodev/devpost-hacks](https://huggingface.co/datasets/twangodev/devpost-hacks):** scraped pages under license "other".

Both match your topic, but "publicly visible" is not permission to build profiles of the participants.

## Head-to-head choices

| Need | Choose | Over | Because |
|---|---|---|---|
| Negotiation training | JobInterview + CaSiNo | Deal or No Deal, CraigslistBargain | Several issues, rewards that can be computed in code, usable licenses |
| CV-to-job evaluation | TalentCLEF 2026, once checked | Djinni | Expert labels and synthetic people, against real CVs with no labels |
| Skill extraction | SkillSpan | ESCO skill-linking | It has a license |
| Agent actions | tau2-bench | tau-bench v1, BFCL | Tests outcomes and policy, not only syntax |
| Memory | LongMemEval, once checked | LoCoMo | MIT rather than non-commercial |
| Privacy | PrivacyLens | ConfAIde | Tests actions, not only opinions |
| Personalization training | Your own owner-mandate data | Synthetic-Persona-Chat | Identity swaps |

[PJB](https://arxiv.org/abs/2603.17386) is another recent CV-to-job benchmark built from real recruitment data. I saw only its abstract and search excerpts, so it is not in the catalog.

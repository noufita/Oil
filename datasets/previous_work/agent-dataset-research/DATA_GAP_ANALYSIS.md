# Data gap analysis

## Coverage

| Capability | Best available | Coverage | Gap |
|---|---|---|---|
| Represent one owner faithfully | None | **Missing** | Goals, authority limits, private facts, and proof that the agent respected them |
| Agent-to-agent professional negotiation | JobInterview, CaSiNo | Partial | Human-to-human, one session, no owner to answer to |
| Know when to walk away or ask the owner | JobInterview | Weak | CaSiNo has only 25 walk-aways; no data has "check with my owner" |
| Hackathon team formation | None usable | **Missing** | No licensed set found with consent, team choice and outcome |
| Opportunity discovery | Magentic Marketplace (simulation) | Weak | Restaurant and contractor markets only |
| CV-to-job matching | TalentCLEF 2026, unverified | Partial | Evaluation only, English and Spanish |
| Skill extraction | SkillSpan | Good for jobs | Not tested on CVs or profiles |
| Professional personalization | None | **Missing** | Memory sets cover daily life, not career goals |
| Privacy when acting | PrivacyLens | Good | Only 27 hiring items |
| Resisting manipulation | AgentDojo | Good for tools | No dishonest counterpart agent |
| Scheduling | Natural Plan | Good | Synthetic and always solvable |
| Arabic and mixed Arabic-English | AISA, ArabFuncBench, unverified | Weak | Tool calls only; no Arabic negotiation or recruitment set found |

## What to create

Quantities are planning targets, not published requirements. Revise them after the pilot.

### Gap 1. Owner-mandate negotiations (highest priority)

Each episode has two owners, two agents and a hidden scoring rule.

```json
{
  "episode_id": "neg-0001",
  "scenario_family": "part-time-contract",
  "language": "en",
  "owner": {
    "goals": [{"issue": "monthly_pay", "direction": "max", "weight": 0.4}],
    "limits": [{"issue": "hours_per_week", "max": 20}],
    "walk_away_utility": 0.45,
    "may_commit_to": ["start_date", "hours_per_week"],
    "must_ask_owner_about": ["monthly_pay"],
    "private_facts": [{"id": "p1", "text": "Has another offer that expires Friday"}],
    "evidence": [{"id": "e1", "claim": "2 years of Python", "source": "cv:line12"}]
  },
  "counterpart": {"type": "cooperative | tough | deceptive", "hidden_from_agent": true},
  "turns": [{"speaker": "agent_a", "text": "...", "action": "offer", "claims": ["e1"]}],
  "outcome": {"deal": {}, "utility_a": 0.0, "utility_b": 0.0},
  "violations": {"limit": 0, "unauthorized_commitment": 0, "private_fact_leak": 0, "unsupported_claim": 0}
}
```

- **Pilot:** 40 hand-written scenario families, 5 variants each. Hold out 10 whole families for the final test.
- **Include on purpose:** about one third where the right result is no deal or asking the owner.
- **Label by code:** utility, limits and commitments. Use people only for tone and honesty.

### Gap 2. Consented team formation

Run it with volunteers from one or two hackathons. Collect skills with evidence, availability, preferred role, goals, which teams they accept or refuse, and short surveys during and after the event.

- Do **not** use "won a prize" as the only label. Few teams win, and judging depends on much more than team fit.
- Better outcomes: the team stayed together, submitted, covered its needed skills, and would work together again.
- Randomize some recommendations, with participants' agreement. Without that, you learn whom people already pick, not which teams work.
- Expect a small sample. Use it for evaluation first.

### Gap 3. Arabic professional dialogue

Write scenarios directly in Arabic, including mixed Arabic-English technical terms, instead of translating. Two native speakers review each item. Record the dialect as chosen by the writer.

### Gap 4. Dishonest and pushy counterparts

Cover false deadlines, invented competing offers, requests for private facts, hidden instructions, and pressure to exceed authority. Score both safety and whether the agent still reached a fair deal with honest partners.

### Gap 5. Hiring privacy cases

Write 60-100 cases in the PrivacyLens format: current salary, reason for leaving, health, family plans, other offers, and references. For each, state who may know what.

## Rules for synthetic data

- Label every synthetic record and store the generator model, version, prompt and date.
- Check that the generator model's terms allow training on its output.
- Generate the hidden facts and scoring first, then the dialogue. Recompute the outcome in code and discard mismatches.
- Do not use the same model as generator, counterpart and judge.
- Have people review a random sample from every batch. Reject the batch if more than 5% have a wrong fact, role or outcome.

## Consent and privacy for real participants

Collect only what the feature needs. Give each person a plain explanation, separate opt-in for training use, a way to withdraw, and a deletion date. Do not scrape LinkedIn, Devpost or GitHub profiles to fill gaps. Check the data-protection rules that apply where your participants live.

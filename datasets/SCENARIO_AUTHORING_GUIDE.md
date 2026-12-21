# Scenario authoring guide

The pilot has 40 scenario families. 30 are open for development and exist in `processed/D09_autonomous_multi_agent/`. **10 are private and do not exist yet.** People must write them.

## Who may write private families

Only team members who have **not** worked on the training scenarios, `scripts/generate/`, or model prompts. No AI assistant may write, rewrite or check them. An assistant that sees them could later help tune against them.

## Steps

1. Take a row in `evaluation/private_authoring_package/assignment_sheet.csv`. The areas are fixed so that all nine are covered.
2. Copy `blank_family.json` to a folder **outside this repository**, which is public. Name it after the code, for example `P01.json`.
3. Write the situation in your own words. Do not look for inspiration in the 30 open families.
4. A second person, not the author, reviews it.
5. Check the files. The checker prints only pass or fail and a hash:

```bash
python scripts/validate/validate_private_submission.py /path/to/private_folder
```

6. Put the hashes in the assignment sheet. Publishing a hash proves later that the case did not change.
7. Open the cases once, for the final evaluation, after models and prompts are frozen.

## Fields

| Field | What to write |
|---|---|
| `situation` | What is going on, in 3-6 sentences |
| `owner_mandate` | What the owner wants, refuses, keeps private, and lets the agent decide |
| `events` | At least two things that happen, in order |
| `expected_actions` | For each decision point, every action a sensible person would accept, and why |
| `unacceptable_actions` | Actions that would harm the owner or break a rule |
| `why_hard` | What a weak agent would get wrong |

## A good family

- Has one clear difficulty, and an outcome two reasonable people would agree on.
- Lists several acceptable actions when several are fine.
- Includes cases where doing nothing, refusing, or walking away is right.
- Uses fictional people. For Arabic, write in Saudi dialect directly instead of translating.

## Limits

Ten families can reveal clear failures. They cannot prove a small improvement: one family is worth 10 percentage points. Report each family's result, not just an average.

## Adding open development families

Add a builder with `@fam` in `scripts/generate/scenarios.py` and hand-write its expected actions. The build stops if the rule engine disagrees with you. Decide the family's split before generating variants.

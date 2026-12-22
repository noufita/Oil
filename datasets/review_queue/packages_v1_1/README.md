# Annotation packages 1.1

One folder per member. Start with the `START_HERE.md` in yours.

| Member | Package | Items | Hours (estimate) | Partner |
|---|---|---|---|---|
| A | Owner alignment | 60 | 2-3 | B |
| A | Negotiation seats | 40 | 3-4 | C |
| B | Agreement check | 100 | 3-4 | C |
| B | Arabic review + writing | 42 + 27 | 4-6 | C |
| B | Recruitment, judge 2 | 200 | 6-8 | D |
| B | Owner alignment | 60 | 2-3 | A |
| C | Agreement check | 100 | 3-4 | B |
| C | Arabic review + writing | 42 + 27 | 4-6 | B |
| C | Negotiation seats, **after** private families P06-P10 | 40 | 3-4 | A |
| D | Recruitment, judge 1 | 200 | 6-8 | B |
| D | Role-play sessions, **after** private families P01-P05 | 16 sessions | 8-10 | volunteers |

Hours are guesses from item counts. Nobody has timed them.

**Order:** Arabic and the agreement check first, then recruitment, owner alignment, negotiation.

## Rules for everyone

1. Work alone. Do not discuss items until both sheets are returned.
2. Do not open `keys_do_not_open/`. It holds rule labels and system names.
3. Do not ask an AI assistant for labels.
4. Unsure? Give your best label and say so in the `unsure` or `comment` column.
5. Keep the column names and item codes. Save as CSV UTF-8.

**C and D write the private families.** They must not open `experiments/`, `scripts/generate/` or `processed/D09_autonomous_multi_agent/` before those are finished.

## Scoring

```bash
python scripts/validate/agreement.py sheet_B.csv sheet_C.csv
```
```bash
python scripts/validate/score_annotations.py recruitment judge_1.csv judge_2.csv
```

Replace `recruitment` with `owner`, `negotiation` or `arabic`. The script refuses blank or invalid cells.

| Result | What to do |
|---|---|
| kappa 0.70 or more | Discuss the disagreements, agree on one label each, keep all three versions |
| 0.40 to 0.69 | Find the unclear rule, rewrite it, label 30 new items |
| Below 0.40 | Stop. The task is not defined well enough |

0.70 is a proposal. The team has not approved it yet. Look at the interval too, because small sheets give rough estimates.

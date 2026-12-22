# Earlier work (kept unchanged)

`agent-dataset-research/` is the team's earlier inspection package, copied file by file. Do not edit it.

Three sample files are left out because this repository is public and their licences are non-commercial: `deal_or_no_deal.jsonl`, `locomo.jsonl`, `opentf_github_toy_derived.jsonl`. They are in the original zip, stored in the git-ignored `restricted/previous_work/`. **Keep your own copy of that zip.**

## How V1 uses it

| Earlier item | In V1 |
|---|---|
| Raw checksums | Compared on every run. All 265 shared files are identical |
| JobInterview worker split (973 / 75 / 154) | Used as is. 25 sessions are flagged and skipped: in 23 the same worker is on both sides, 2 lack one accepted offer |
| CaSiNo priority-pair split (737 / 128 / 165) | Used as is. The official split is kept in the field `official_split` |
| SkillSpan de-duplicated line numbers | Used, plus near-duplicate removal, which the plan listed as not done yet |
| WorkBench template split | Stored as `template_split` in the WorkBench index. Prompt tuning only |
| 40 families, 5 variants each | 30 open families built with 5 variants. 10 private families await their authors |
| Utility recomputation | Repeated independently. Same results: 677 of 1,005 CaSiNo deals are Pareto-optimal in both |
| Approved evaluation sets | All 10 are indexed, or stored as restricted data (Deal or No Deal) |
| Other candidates (HackRep, xLAM, PersonaMem and others) | Not processed. Listed in `DATASET_CATALOG.csv` with the earlier recommendation |

## Open questions from the plan, now answered

- **TalentCLEF 2026:** downloaded and inspected. CC-BY-4.0, no Task A training set, test labels not released.
- **ESCO skill-linking licence:** the authors' company publishes it on Hugging Face under CC-BY-4.0.
- **SOTOPIA licence:** the card names CC-BY-SA-4.0, as the repository does. Terms on the model-written text are still unchecked.
- **Djinni:** still unresolved.

## Where V1 differs from the plan

- The plan asks to store the generator model, version and prompt for synthetic records. V1 text comes from fixed templates in `scripts/generate/`, so the code and seed are the record. The model that helped write the templates is not named in the files.
- The plan asks for about one third "no deal" or "ask the owner" cases. In V1, 43% of offer decisions are one of these two.
- **Hiring-privacy cases (plan: 60-100)** and **dishonest counterparts** are only lightly covered. Both stay on the gap list.

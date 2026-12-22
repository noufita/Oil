# Team task allocation

Four members, called A to D. Swap names freely, but keep two rules:

- **C and D write the private families**, so they must stay away from `scripts/generate/`, the open scenarios and model prompts.
- **B and C need native Saudi Arabic.** If that does not fit, move T03 and T04 to whoever does.

Hours are estimates for a person, based on item counts. They have not been measured. Full detail: `TEAM_TASK_ALLOCATION.csv`.

| Member | Can start now | Later |
|---|---|---|
| A (data and engineering) | T07 Get account- or form-gated sources: SADA, MADAR, GAIA, KSU corpus (2-4 h)<br>T08 Settle licences: Saudilang, Djinni, ToolBench, SOTOPIA, ESCO wording, custom data (2-3 + waiting h)<br>T12 Run a real model on the open dev families (8-12 h) | T11 Process newly obtained sources (after T07, 10-16 h) |
| B (annotation and Arabic) | T01 Label the 100-item agreement sheets (annotator A) (3-4 h)<br>T03 Review Arabic drafts, then write originals (reviewer A) (6-8 h) | T09 Judge 200 candidate-job pairs (first judge) (after T01,T02, 6-8 h)<br>T15 Rate 50 rows of each public Saudi candidate (after T03, 2-3 h) |
| C (annotation, Arabic, private families) | T02 Label the 100-item agreement sheets (annotator B) (3-4 h)<br>T04 Review Arabic drafts, then write originals (reviewer B) (6-8 h)<br>T06 Write private families P06-P10 (8-10 h) | T16 Write 60 hiring-privacy cases (after T06, 10-12 h) |
| D (private families and hiring judgement) | T05 Write private families P01-P05 (8-10 h)<br>T13 Rewrite 60 synthetic CVs and posts in natural English (5-6 h) | T10 Judge the same 200 pairs (second judge) (after T01,T02, 6-8 h)<br>T14 Role-play 20 three-party negotiations in text chat (after T01,T02, 10-12 h) |

## Working without collisions

1. Nobody edits `raw/` or `processed/`. Raw is read-only, and processed is rebuilt by scripts.
2. Each task writes only to the place in the `writes_only_to` column.
3. Change schemas only in `scripts/validate/build_schemas.py`, through a pull request that another member approves.
4. Before merging, run `python scripts/run_pipeline.py`. A `FAIL` blocks the merge.
5. Use one branch per task, named after its ID.

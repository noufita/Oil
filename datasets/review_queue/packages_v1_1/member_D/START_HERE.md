# Member D

**First:** private families P01-P05 (`datasets/SCENARIO_AUTHORING_GUIDE.md`). Keep them outside this repository.

## 1. Recruitment, judge 1 (`recruitment_200_judge_1.csv`, 6-8 h)

Read the job, then the candidate. Give one label.

| Label | Meaning |
|---|---|
| 3 | Every essential skill is shown by a project, certificate or reference. Hours, language, place and experience fit |
| 2 | Every essential skill is claimed and nothing contradicts it. Everything else fits |
| 1 | Exactly one condition fails |
| 0 | Two or more fail |

- `main_reason`: a few words, such as "no evidence for SQL".
- `would_you_interview`: your own hiring judgement, even if it differs from the label. This is the most valuable column.

**Example 1.** Job: essential Python and SQL, 2 years, remote, 6 hours a week. Candidate: 3 years, Python in a project, SQL listed without proof, 10 hours free. Label **2**: SQL is only claimed. Interview: `ask_first`.

**Example 2.** Same job. Candidate: 1 year, strong Python project, no SQL. Label **0**: experience and SQL both fail.

**Example 3.** Same job. Candidate: 3 years, "5 years of SQL". Label **1**: the claim is longer than the career, so SQL counts as not met.

## 2. Role-play (`roleplay/`, 8-10 h with volunteers)

This is our only planned source of new human refusals. The current training data has 114 rejections and 16 walk-aways.

1. Find 3 to 5 adult volunteers per session. Each signs a consent form: the text will be published without names.
2. Open `S01.md`. Send everyone the shared part, and each person only their own secret part.
3. They chat in their own Saudi dialect for up to 15 minutes. The lead proposes first.
4. Everybody must accept the same deal. Anyone may leave.
5. Copy the chat into `transcript_template.csv`, one row per message, and fill in `outcomes_template.csv`.

**Do not** say whether a deal is possible, push people to agree, or record names, phone numbers or real employers.
Every proposal needs an answer: `accept`, `reject`, `counter` or `walk_away`. Mark it even if the words were polite.

**Example.** "والله ما يناسبني الأحد، خلوها الثلاثاء" is `counter`. "ما أشوف إنه يناسبني، موفقين" is `walk_away`.

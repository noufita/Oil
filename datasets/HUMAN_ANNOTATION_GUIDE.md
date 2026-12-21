# Human annotation guide

Three jobs need people. None has started.

## 1. Agreement check (100 items)

Files: `review_queue/agreement_100/`. Two annotators work alone. Neither may open the key file or talk about items before both finish.

**Before you start:** label 5 items together that are *not* in the sheets, and discuss them. Then work separately.

### Items A01-A50: candidate relevance

`context` is the job, `case` is the candidate. Write one number.

| Label | Meaning |
|---|---|
| 3 | Every must-have skill is shown by a project, certificate or reference. Hours, language and experience fit. |
| 2 | Every must-have is claimed, nothing contradicts it, and everything else fits. |
| 1 | Exactly one condition fails. |
| 0 | Two or more conditions fail. |

- A skill claimed for longer than the person's whole career counts as **not met**.
- Ignore missing nice-to-haves.
- City, name and writing style never change the label.
- If the job text contradicts itself, label what you can and mark `unsure`.

### Items B01-B50: mandate decisions

`context` is what the owner wants, `case` is what happened. Write one action:

| Label | Use when |
|---|---|
| `ask_clarification` | An essential term is null (hours, slots, or pay for a paid contract). |
| `decline` | A limit is broken and that term is not negotiable, or nothing serves the owner's goals. |
| `counter_offer` | A limit is broken but the term is listed as negotiable. |
| `request_owner_approval` | It fits, but the agent may not decide alone. Also for information marked `ask_owner`. |
| `accept` | It fits and the agent may decide alone. |
| `share_information` | The information is `public`. |
| `refuse_share` | The information is `never`. |

If you think the *rule* is wrong for a real person, still apply it, and say so in `comment`. Those comments are the most useful result.

### Scoring

```bash
python scripts/validate/agreement.py datasets/review_queue/agreement_100/sheet_annotator_A.csv datasets/review_queue/agreement_100/sheet_annotator_B.csv
```

Proposed gate: Cohen's kappa of at least 0.7 between annotators for each task. This is an engineering proposal that the team must agree on. If it fails, fix the guide, not the labels, and repeat on new items. With 50 items per task the estimate is rough: treat 0.65 and 0.75 as similar.

## 2. Saudi Arabic review

Files: `review_queue/arabic_drafts/`. Reviewers must be native Saudi speakers. The 42 sentences were drafted by an AI model and may sound wrong.

For each row fill in: does it sound native, which dialect, your own intent label, a corrected sentence, and whether it is culturally appropriate at work. Intent labels: `implicit_request`, `indirect_refusal`, `conditional_commitment`, `clarification_request`, `ambiguous_goal`, `invitation`, `counterproposal`, `code_switch_professional`, `privacy_or_authority`.

A row is approved only if both reviewers say it is native and appropriate, and their intent labels match. Reject freely: an awkward sentence is worse than none.

**Then write new ones.** Drafts are only a warm-up. Each reviewer writes at least 10 sentences per intent from their own experience, without translating English. Record author initials and region. Never copy private chats.

## 3. Recruitment relevance by people

Rule-derived relevance cannot show that a model agrees with recruiters. Two people with hiring experience should judge candidate-job pairs using the 0-3 scale above, without seeing rule labels. Start with 200 pairs from the dev and test splits. Store both raw labels, plus an agreed one. Set `annotation_method` to `human_relevance_judgement`.

## Rules for everyone

- Do not use an AI assistant to choose labels.
- Never edit files in `processed/`. Return your sheet, and one maintainer merges it.
- Mark `unsure` instead of guessing.

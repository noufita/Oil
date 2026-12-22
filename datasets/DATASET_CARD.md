# Professional Multi-Agent Dataset V1 (pilot)

Data for training and testing agents that represent people in recruitment and hackathon team formation. Version `1.0.0-pilot`. Counts: `DATASET_READINESS_REPORT.md`.

## What is inside

| Kind of data | Where | How far to trust it |
|---|---|---|
| **Real human data** | SkillSpan, JobInterview, CaSiNo | Expert or logged labels. Negotiation shows what people did, not what was best |
| **Human meetings** | AMI, ICSI, HACKED | Human-labelled dialogue acts (AMI, ICSI) and themes (HACKED). HACKED is one real hackathon team |
| **Shared-task data** | TalentCLEF 2025 and 2026 | CVs are synthetic, derived from real data. Task A is development only |
| **Official taxonomy** | ESCO 1.1.1 (English, Arabic), O*NET 31.1 | Edited by the European Commission and the U.S. Department of Labor. The Arabic is formal, not dialect |
| **Synthetic, rule labels** | Profiles, opportunities, relevance, mandates, tools, memory, scenarios | Correct under stated rules. No human has reviewed it |
| **Synthetic, optimiser labels** | Teams, multi-party instances | Mathematically checked. Not a human preference |
| **Executed trajectories** | 300 runs of two scripted policies | Real simulator logs. **No language model was run** |
| **AI-drafted Arabic** | 42 sentences in `review_queue/` | Not usable until native speakers approve |

People, organisations and opportunities in the custom data are fictional. "Verified" evidence means verified *inside the fiction*.

## Who made the labels

An AI assistant wrote the templates and rules. Labels come from deterministic code, and a separate validator re-checks them. The same assistant wrote both, so this is not independent review. That is why the human gates stay open.

## Intended use

Pilot training, pipeline testing, error analysis. **Not** for screening real applicants, and not for claims about hiring quality.

## Known risks

- Names, cities and gendered first names appear in CVs. Relevance rules ignore them, and ranking exports mask names. No fairness study was done.
- JobInterview and CaSiNo workers are crowd workers, mostly writing about invented goals.
- Synthetic text is repetitive and uses taxonomy wording.
- Train and test share the same label rules in synthetic collections.

## Rebuild

```bash
pip install -r requirements.txt
```

```bash
python scripts/run_pipeline.py --download
```

## Attribution

See `DATASET_LICENSES.md`. This publication uses the ESCO classification of the European Commission. This includes information from the O*NET 31.1 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under the CC BY 4.0 license and modified. O*NET is a trademark of USDOL/ETA. AMI and ICSI corpora are CC BY 4.0. Please cite Flus et al. 2025 (HACKED), the TalentCLEF organisers, Zhang et al. 2022 (SkillSpan), Yamaguchi et al. 2021 (JobInterview) and Chawla et al. 2021 (CaSiNo).

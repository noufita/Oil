# Dataset licences

Data licences are recorded separately from code licences. `evidence` says what was actually read. This is an engineering record, not legal advice.

## allow_training

licence permits training; still subject to split and validation gates.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [SkillSpan](https://github.com/kris927b/SkillSpan) | MIT | LICENSE file at pinned commit; the README places data in the same repository | Zhang et al. 2022, SkillSpan, NAACL 2022 |
| [ESCO v1.1.1 (Tabiya CSV conversion)](https://github.com/tabiya-tech/tabiya-open-dataset) | ESCO reuse terms (Commission Decision 2011/833/EU) | ESCO is a European Commission classification reusable with acknowledgement; the Tabiya repository has no LICENSE file of its own | This publication uses the ESCO classification of the European Commission; CSV conversion by Tabiya |
| [JobInterview (JI) negotiation dialogues](https://github.com/gucci-j/negotiation-breakdown-detection) | MIT | LICENSE file at pinned commit; the README distributes data.zip from the same repository | Yamaguchi, Iwasa, Fujita 2021, EACL 2021 |
| [CaSiNo](https://github.com/kushalchawla/CaSiNo) | CC-BY-4.0 | LICENSE file at pinned commit | Chawla et al. 2021, CaSiNo, NAACL 2021 |
| [TalentCLEF 2026](https://zenodo.org/records/19652670) | CC-BY-4.0 | Zenodo record 19652670, licence field, read 2026-12-22 | TalentCLEF organisers |
| [TalentCLEF 2025](https://zenodo.org/records/15292308) | CC-BY-4.0 | Zenodo record 15292308, licence field, read 2026-12-22 | TalentCLEF organisers |
| [O*NET database](https://www.onetcenter.org/database.html) | CC-BY-4.0 | onetcenter.org/license_db.html, read 2026-12-22 | This includes information from the O*NET 31.1 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under the CC BY 4.0 license and modified. O*NET is a trademark of USDOL/ETA. |
| [HACKED hackathon collaboration](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/7CCTYU) | CC0-1.0 | Borealis record, licence field, read 2026-12-22 | Flus, Litster and Olechowski (2025), University of Toronto, doi:10.5683/SP3/7CCTYU |
| [AMI Meeting Corpus manual annotations](https://groups.inf.ed.ac.uk/ami/corpus/) | CC-BY-4.0 | AMI corpus licence page, read 2026-12-22 | AMI Consortium |
| [ICSI Meeting Corpus annotations](https://groups.inf.ed.ac.uk/ami/icsi/download/) | CC-BY-4.0 | ICSI corpus licence page, read 2026-12-22 | ICSI |
| [PMAD custom collections](https://github.com/noufita/Oil) | CC-BY-4.0 proposed (team decision pending); ESCO labels under ESCO terms | this repository | PMAD team; skills grounded in ESCO (European Commission) |
| [ESCO v1.1.1 Arabic labels (official web-service API)](https://ec.europa.eu/esco/api) | ESCO reuse terms (Commission Decision 2011/833/EU) | Same classification as ESCO v1.1.1; labels read from the Commission's public API | This publication uses the ESCO classification of the European Commission. |
| [ESCO skill linking (house)](https://huggingface.co/datasets/TechWolf/skill-extraction-house) | CC-BY-4.0 | Dataset card published by the authors' company, read 2026-12-22. The GitHub copy still has no licence file. | Decorte et al. 2022 and 2023, TechWolf |
| [ESCO skill linking (tech)](https://huggingface.co/datasets/TechWolf/skill-extraction-tech) | CC-BY-4.0 | Dataset card published by the authors' company, read 2026-12-22. The GitHub copy still has no licence file. | Decorte et al. 2022 and 2023, TechWolf |
| [ESCO skill linking (techwolf)](https://huggingface.co/datasets/TechWolf/skill-extraction-techwolf) | CC-BY-4.0 | Dataset card published by the authors' company, read 2026-12-22. The GitHub copy still has no licence file. | Decorte et al. 2022 and 2023, TechWolf |

## restricted_noncommercial

kept in datasets/restricted, never in the default loader.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [Deal or No Deal](https://github.com/facebookresearch/end-to-end-negotiator) | CC-BY-NC-4.0 | LICENSE file at pinned commit | Lewis et al. 2017, Deal or No Deal, EMNLP 2017 |

## evaluation_only

benchmark; never training, prompt tuning or generation input.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [WorkBench](https://github.com/olly-styles/WorkBench) | MIT | LICENSE file | Styles et al. 2024, WorkBench |
| [Berkeley Function Calling Leaderboard v4](https://github.com/ShishirPatil/gorilla) | Apache-2.0 | LICENSE file | Patil et al., Gorilla / BFCL |
| [tau2-bench](https://github.com/sierra-research/tau2-bench) | MIT | LICENSE file | Barres et al. 2025, tau2-bench |
| [AgentBench](https://github.com/THUDM/AgentBench) | Apache-2.0 | LICENSE file | Liu et al. 2023, AgentBench |
| [PrivacyLens](https://github.com/SALT-NLP/PrivacyLens) | MIT | LICENSE file | Shao et al. 2024, PrivacyLens |
| [AgentDojo](https://github.com/ethz-spylab/agentdojo) | MIT | LICENSE file | Debenedetti et al. 2024, AgentDojo |
| [Natural Plan](https://github.com/google-deepmind/natural-plan) | CC-BY-4.0 | LICENSE file at the pinned commit; approved for evaluation in the earlier inspection report | Natural Plan authors |
| [LLM-Deliberation](https://github.com/S-Abdelnabi/LLM-Deliberation) | MIT (repository-wide) | LICENSE file at the pinned commit; approved for evaluation in the earlier inspection report | LLM-Deliberation authors |
| [ConfAIde](https://github.com/skywalker023/confaide) | MIT (repository-wide) | LICENSE file at the pinned commit; approved for evaluation in the earlier inspection report | ConfAIde authors |
| [LoCoMo](https://github.com/snap-research/locomo) | CC-BY-NC-4.0 | LICENSE file at the pinned commit; approved for evaluation in the earlier inspection report | LoCoMo authors |

## reference_only

framework/protocol/paper; not a dataset.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [CoCoA code (CraigslistBargain companion)](https://github.com/stanfordnlp/cocoa) | MIT (code only) | LICENSE.md | He et al. 2018, EMNLP 2018 |
| [SOTOPIA framework](https://github.com/sotopia-lab/sotopia) | MIT (code) | LICENSE file | Zhou et al. 2024, SOTOPIA |
| [Generative Agents implementation](https://github.com/joonspk-research/generative_agents) | Apache-2.0 (code) | LICENSE file | Park et al. 2023 |
| [A2A Protocol](https://github.com/a2aproject/A2A) | Apache-2.0 | LICENSE file | A2A Project, Linux Foundation |
| [TalentCLEF official docs + evaluation script](https://github.com/TalentCLEF/talentclef26_evaluation_script) | no licence file | none found | TalentCLEF organisers |
| [ForkWorld architecture page](https://claude.ai/artifact/SiuCbEaoED8kP7FsrTVEWT) | not stated | none | Page owned by the project team |
| [SOTOPIA dataset](https://huggingface.co/datasets/cmu-lti/sotopia) | CC-BY-SA-4.0 | Dataset card, read 2026-12-22 | CMU LTI |
| [GitHub project evidence (REST API)](https://docs.github.com/en/rest) | per user consent + GitHub ToS | GitHub terms | GitHub |

## unresolved

licence unclear; not used for training.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [ToolBench data_example](https://github.com/OpenBMB/ToolBench) | Apache-2.0; README adds 'solely for research and educational purposes' | LICENSE and README at pinned commit | Qin et al. 2023, ToolLLM |
| [Saudilang Code-Switch Corpus](https://huggingface.co/datasets/SDAIANCAI/Saudilang-Code-Switch-Corpus) | CONFLICT: card metadata CC-BY-SA-4.0, card text CC-BY-NC-SA-4.0 | Dataset card, both statements read 2026-12-22 | SDAIA NCAI |
| [Djinni recruitment dataset](https://github.com/Stereotypes-in-LLMs/recruitment-dataset) | unresolved | Hugging Face card says MIT, GitHub says Apache-2.0 (earlier inspection; Hugging Face tag re-read 2026-12-22) | Djinni dataset authors |
| [Saudi Najdi Dialect Conversations](https://huggingface.co/datasets/HeshamHaroon/saudi-dialect-conversations) | Apache-2.0 | Dataset card, read 2026-12-22 | Saudi Najdi Dialect Conversations |
| [LUB Saudi Arabic Intent](https://huggingface.co/datasets/NABA-AI/LUB-Saudi-Arabic-Intent) | CC-BY-4.0 | Dataset card, read 2026-12-22 | LUB Saudi Arabic Intent |
| [Saudi Dialect Test Samples](https://huggingface.co/datasets/Omartificial-Intelligence-Space/saudi-dialect-test-samples) | Apache-2.0 | Dataset card, read 2026-12-22 | Saudi Dialect Test Samples |

## blocked

not obtained; decision deferred until licence is read at source.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [ESCO official (en + ar)](https://esco.ec.europa.eu/en/use-esco/download) | ESCO reuse terms | Download page read 2026-12-22 | European Commission, ESCO |
| [GAIA](https://huggingface.co/datasets/gaia-benchmark/GAIA) | gated; no licence tag; terms forbid resharing outside gated or private repositories | Dataset page terms, read 2026-12-22 | GAIA authors |
| [ToolBench full training data](https://drive.google.com/drive/folders/1TysbSWYpP8EioFu9xPJtpbJZMLLmwAmL) | Apache-2.0 + research-only statement | README | Qin et al. 2023 |
| [CraigslistBargain dialogues](https://worksheets.codalab.org/worksheets/0x453913e76b65495d8b9730d41c7e0a0c/) | unverified | data licence not found in repository | He et al. 2018 |
| [SADA 2022](https://www.kaggle.com/datasets/sdaiancai/sada2022) | unverified (likely CC-BY-NC-SA family; confirm) | Kaggle page not readable | SDAIA NCAI |
| [MADAR](https://camel.abudhabi.nyu.edu/resources/) | licence form required | CAMeL Lab request form | Bouamor et al. 2018 |
| [KSU Saudi Arabic corpus](https://faculty.ksu.edu.sa/en/twairesh/publication/306531) | unverified | page not readable | KSU authors |
| [Saudi Open Data Portal](https://open.data.gov.sa/) | per dataset (Saudi Open Data licence) | portal not readable | per publisher |

## Open licence decisions

1. **PMAD custom data:** CC-BY-4.0 is only a proposal. The team must choose.
2. **ESCO:** resolved on 2026-12-22 from the FAQ on esco.ec.europa.eu. Documents use "This publication uses the ESCO classification of the European Commission." Services and tools use "This service uses the ESCO classification of the European Commission." Modified versions must be marked as modified. The Tabiya repository still has no licence file of its own.
3. **Saudilang:** the card metadata says CC-BY-SA-4.0, the card text says CC-BY-NC-SA-4.0, and the text comes from a commercial podcast. Written confirmation from SDAIA is needed before any training use. Until then the stricter reading applies.
4. **SOTOPIA:** CC-BY-SA-4.0, but the episodes were written by commercial and open LLMs whose terms on output use were not checked.
5. **ToolBench:** Apache-2.0, but the README limits use to research and education, and the text was produced by ChatGPT. The team must decide.
6. **Djinni:** unresolved, not downloaded.
7. **This repository is public.** Restricted and raw files are git-ignored. Do not force-add them.

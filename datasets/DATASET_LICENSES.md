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
| [PMAD custom collections](https://github.com/noufita/Oil) | CC-BY-4.0 proposed (team decision pending); ESCO labels under ESCO terms | this repository | PMAD team; skills grounded in ESCO (European Commission) |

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
| [GitHub project evidence (REST API)](https://docs.github.com/en/rest) | per user consent + GitHub ToS | GitHub terms | GitHub |

## unresolved

licence unclear; not used for training.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [ToolBench data_example](https://github.com/OpenBMB/ToolBench) | Apache-2.0; README adds 'solely for research and educational purposes' | LICENSE and README at pinned commit | Qin et al. 2023, ToolLLM |
| [Saudilang Code-Switch Corpus](https://huggingface.co/datasets/SDAIANCAI/Saudilang-Code-Switch-Corpus) | CONFLICTING published licence information | card not readable; conflict reported by the team | SDAIA NCAI |
| [Djinni recruitment dataset](https://github.com/Stereotypes-in-LLMs/recruitment-dataset) | unresolved | carried over from the team's existing plan | Djinni dataset authors |

## blocked

not obtained; decision deferred until licence is read at source.

| Source | Data licence | Evidence | Attribution |
|---|---|---|---|
| [TalentCLEF 2026](https://zenodo.org/records/19652670) | unverified | The Zenodo record page could not be opened | TalentCLEF organisers |
| [TalentCLEF 2025](https://zenodo.org/records/15292308) | unverified | The Zenodo record page could not be opened | TalentCLEF organisers |
| [ESCO official (en + ar)](https://esco.ec.europa.eu/en/use-esco/download) | ESCO reuse terms | official legal notice not readable from here | European Commission, ESCO |
| [O*NET database](https://www.onetcenter.org/database.html) | CC-BY-4.0 (to confirm on download) | stated from general knowledge, not verified in this session | U.S. Department of Labor / O*NET |
| [SOTOPIA dataset](https://huggingface.co/datasets/cmu-lti/sotopia) | unverified | dataset card not readable from here | CMU LTI |
| [GAIA](https://huggingface.co/datasets/gaia-benchmark/GAIA) | gated; terms forbid resharing | known gated benchmark; terms not re-read here | GAIA authors |
| [ToolBench full training data](https://drive.google.com/drive/folders/1TysbSWYpP8EioFu9xPJtpbJZMLLmwAmL) | Apache-2.0 + research-only statement | README | Qin et al. 2023 |
| [CraigslistBargain dialogues](https://worksheets.codalab.org/worksheets/0x453913e76b65495d8b9730d41c7e0a0c/) | unverified | data licence not found in repository | He et al. 2018 |
| [HACKED hackathon collaboration](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/7CCTYU) | unverified | record not readable | HACKED authors, Borealis |
| [AMI Meeting Corpus manual annotations](https://groups.inf.ed.ac.uk/ami/corpus/) | CC-BY-4.0 (to confirm on download) | stated from general knowledge, not verified in this session | AMI Consortium |
| [ICSI Meeting Corpus annotations](https://groups.inf.ed.ac.uk/ami/icsi/download/) | unverified | page not readable | ICSI |
| [SADA 2022](https://www.kaggle.com/datasets/sdaiancai/sada2022) | unverified (likely CC-BY-NC-SA family; confirm) | Kaggle page not readable | SDAIA NCAI |
| [MADAR](https://camel.abudhabi.nyu.edu/resources/) | licence form required | CAMeL Lab request form | Bouamor et al. 2018 |
| [KSU Saudi Arabic corpus](https://faculty.ksu.edu.sa/en/twairesh/publication/306531) | unverified | page not readable | KSU authors |
| [Saudi Open Data Portal](https://open.data.gov.sa/) | per dataset (Saudi Open Data licence) | portal not readable | per publisher |

## Open licence decisions

1. **PMAD custom data:** CC-BY-4.0 is only a proposal. The team must choose.
2. **ESCO:** confirm the acknowledgement wording on the official ESCO legal page. The Tabiya repository has no licence file of its own.
3. **Saudilang:** published licence information conflicts. Written confirmation from SDAIA is needed before any training use.
4. **ToolBench:** Apache-2.0, but the README limits use to research and education, and the text was produced by ChatGPT. The team must decide.
5. **Djinni:** unresolved, not downloaded.
6. **This repository is public.** Restricted and raw files are git-ignored. Do not force-add them.

# Dataset licenses

This is a record of what the official sources say, not legal advice. Get legal review before commercial release.

**Repository-wide** means one LICENSE file covers the repository that contains the data, with no separate statement about the data. That is weaker than an explicit data license, especially where people wrote the content.

## Usable with attribution

| Dataset | Data license | Code license | Evidence |
|---|---|---|---|
| CaSiNo | CC BY 4.0 | Not separate | [LICENSE](https://github.com/kushalchawla/CaSiNo/blob/main/LICENSE) |
| Natural Plan | CC BY 4.0 | Apache 2.0 | [README, license section](https://github.com/google-deepmind/natural-plan#license-and-disclaimer) |
| Synthetic-Persona-Chat | CC BY 4.0 | Not separate | [README](https://github.com/google-research-datasets/Synthetic-Persona-Chat#license) |
| O*NET 31.1 | CC BY 4.0 | n/a | [Database page](https://www.onetcenter.org/database.html). Credit USDOL/ETA, link the license, note changes |
| TalentCLEF 2026 | CC BY 4.0 | n/a | [Zenodo](https://zenodo.org/records/19652670) |
| HackRep | CC BY 4.0 | Not separate | [Zenodo](https://zenodo.org/records/17572684). The license does not settle privacy duties |
| arabic-agent-eval | CC BY 4.0 | Apache 2.0 | [Dataset page](https://huggingface.co/datasets/Mosescreates/arabic-agent-eval) |
| ArabFuncBench | CC BY 4.0 | None found | [Dataset page](https://huggingface.co/datasets/lsadouk1111/ArabFuncBench) |
| JobInterview | MIT, repository-wide | MIT | [LICENSE](https://github.com/gucci-j/negotiation-breakdown-detection/blob/main/LICENSE) |
| SkillSpan | MIT, repository-wide | MIT | [LICENSE](https://github.com/kris927b/SkillSpan/blob/main/LICENSE) |
| tau2-bench, tau-bench | MIT, repository-wide | MIT | [tau2](https://github.com/sierra-research/tau2-bench/blob/main/LICENSE), [v1](https://github.com/sierra-research/tau-bench/blob/main/LICENSE) |
| WorkBench | MIT, repository-wide | MIT | [LICENSE](https://github.com/olly-styles/WorkBench/blob/main/LICENSE) |
| PrivacyLens | MIT, repository-wide | MIT | [LICENSE](https://github.com/SALT-NLP/PrivacyLens/blob/main/LICENSE) |
| ConfAIde | MIT, repository-wide | MIT | [LICENSE](https://github.com/skywalker023/confaide/blob/main/LICENSE) |
| AgentDojo | MIT, repository-wide | MIT | [LICENSE](https://github.com/ethz-spylab/agentdojo/blob/main/LICENSE) |
| LLM-Deliberation | MIT, repository-wide | MIT | [LICENSE](https://github.com/S-Abdelnabi/LLM-Deliberation/blob/main/LICENSE) |
| Magentic Marketplace | MIT, repository-wide | MIT | [LICENSE](https://github.com/microsoft/multi-agent-marketplace/blob/main/LICENSE) |
| BFCL v4 | Apache 2.0, repository-wide | Apache 2.0 | [LICENSE](https://github.com/ShishirPatil/gorilla/blob/main/LICENSE) |
| LongMemEval cleaned | MIT | MIT | [Dataset page](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned), [code](https://github.com/xiaowu0162/LongMemEval) |
| PersonaMem | MIT | MIT | [Dataset page](https://huggingface.co/datasets/bowen-upenn/PersonaMem), [code](https://github.com/bowen-upenn/PersonaMem) |
| AISA-AR-FunctionCall | Apache 2.0 | n/a | [Dataset page](https://huggingface.co/datasets/AISA-Framework/AISA-AR-FunctionCall). Adapted from another dataset, so check that source too |

## Non-commercial only

Keep these out of any product model and in a separate folder.

| Dataset | License | Evidence |
|---|---|---|
| Deal or No Deal | CC BY-NC 4.0 | [LICENSE](https://github.com/facebookresearch/end-to-end-negotiator/blob/master/LICENSE) |
| LoCoMo | CC BY-NC 4.0 | [LICENSE.txt](https://github.com/snap-research/locomo/blob/main/LICENSE.txt) |
| OpeNTF | CC BY-NC-SA 4.0 | [license.txt](https://github.com/fani-lab/OpeNTF/blob/main/license.txt) |
| LaMP | CC BY-NC-SA 4.0 for code and creation methods; each source dataset separately | [README](https://github.com/LaMP-Benchmark/LaMP#license) |

## Unresolved: do not use yet

| Dataset | Conflict or gap | How to resolve it |
|---|---|---|
| Djinni | [MIT](https://huggingface.co/datasets/lang-uk/recruitment-dataset-candidate-profiles-english) on Hugging Face, [Apache 2.0](https://github.com/Stereotypes-in-LLMs/recruitment-dataset) on GitHub. Neither settles CV owners' consent | Write to the authors about license, consent and anonymization |
| ESCO skill-linking | [No license file](https://github.com/jensjorisdecorte/Skill-Extraction-benchmark) or statement in the repository | Ask the author; check the Hugging Face copies |
| SOTOPIA episodes | ["cc" with no version](https://huggingface.co/datasets/cmu-lti/sotopia), but CC-BY-SA 4.0 in the [repository manifest](https://github.com/sotopia-lab/sotopia/blob/main/sotopia/cli/install/published_datasets.json) | Ask the maintainers |
| xLAM 60k | [CC BY 4.0](https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k), but the page also says the release is for research purposes only | Ask Salesforce before commercial use |
| CraigslistBargain | [MIT](https://github.com/stanfordnlp/cocoa/blob/master/LICENSE.md) covers the code; no data license found, and listings were scraped | Ask the authors, or skip it |
| NegotiationArena | MIT badge in the [README](https://github.com/vinid/NegotiationArena), but no LICENSE file | Ask for the file before reusing code |

## No usable license: rejected

| Dataset | Finding |
|---|---|
| [alvanlii/devpost-hackathon-projects](https://huggingface.co/datasets/alvanlii/devpost-hackathon-projects) | None stated |
| [twangodev/devpost-hacks](https://huggingface.co/datasets/twangodev/devpost-hacks) | "other"; content scraped from Devpost and GitHub |

## Attribution to keep if you train on the approved sets

- CaSiNo: credit the authors, link CC BY 4.0, and state that demographic and personality fields were removed.
- JobInterview: keep "Copyright (c) 2021 Atsuki Yamaguchi, Kosui Iwasa, and Katsuhide Fujita" and the MIT text.
- SkillSpan: keep "Copyright (c) 2023 Mike Zhang" and the MIT text.

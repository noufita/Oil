#!/usr/bin/env bash
# Fetch ONLY the needed files from official repositories, pinned to the inspected commits.
# Usage: bash 00_fetch.sh [RAW_DIR]     (needs git, unzip; about 350 MB on disk)
# Originals in RAW_DIR are never modified by any later script.
set -euo pipefail
RAW="${1:-raw}"; mkdir -p "$RAW"; RAW="$(cd "$RAW" && pwd)"
export GIT_LFS_SKIP_SMUDGE=1 GIT_TERMINAL_PROMPT=0
get(){ # repo dir sha paths...
  local repo=$1 d="$RAW/$2" sha=$3; shift 3
  if [ ! -d "$d/.git" ]; then git init -q "$d"; git -C "$d" remote add origin "https://github.com/$repo.git"
    git -C "$d" config extensions.partialClone origin; git -C "$d" config remote.origin.promisor true; git -C "$d" config remote.origin.partialclonefilter blob:none; fi
  git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$sha"
  git -C "$d" checkout -q "$sha" -- "$@"; echo "$sha" > "$d.commit"; echo "ok $repo@${sha:0:10}"; }
get kushalchawla/CaSiNo casino 2f6ed4a6a55110152a7699fbaa8150d6036314be data LICENSE README.md
get facebookresearch/end-to-end-negotiator dond bbb93bbf00f69fced75d5c0d22e855bda07c9b78 src/data/negotiate LICENSE README.md
get gucci-j/negotiation-breakdown-detection jobinterview d4c2bf63b4da95b342fd952065f9ad3e97179134 data.zip helper LICENSE README.md
get kris927b/SkillSpan skillspan 2ccf3de5b5af7a5409b8dd814fb1315dd6e0ae1b data LICENSE README.md
get jensjorisdecorte/Skill-Extraction-benchmark skillbench 19305c85e35a74fb2a5128d8ee3798b06470b596 data
get google-research-datasets/Synthetic-Persona-Chat spc 1f367a0f05d388ca96ebbbc9e5752ab19ac76510 data README.md
get snap-research/locomo locomo 3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376 data/locomo10.json LICENSE.txt
get google-deepmind/natural-plan naturalplan ca76db336072ff8931db43bc1ca8d381038cf073 data LICENSE README.md
get skywalker023/confaide confaide 3174c63e689226189675a740b7bf9053f10bae50 benchmark LICENSE README.md
get SALT-NLP/PrivacyLens privacylens 9c2ee07b080dc54ed4924af11d9751e81753c94d data LICENSE README.md
get sierra-research/tau-bench taubench 59a200c6d575d595120f1cb70fea53cef0632f6b tau_bench/envs LICENSE README.md
get sierra-research/tau2-bench tau2 9daa383b5fe51615248e320759c86a9e100ba5fa data/tau2/domains/airline data/tau2/domains/retail data/tau2/domains/telecom LICENSE README.md
get olly-styles/WorkBench workbench 49c7dfd00c03d384ec59ea57374f50b766aa5613 data/processed LICENSE README.md
get fani-lab/OpeNTF opentf eba591eff8e6964663e7d0636b9f71528d3ce3d0 data/gith license.txt
get S-Abdelnabi/LLM-Deliberation llmdelib 78e11e04ba89b9d888cb006f57bad696584a32f1 games_descriptions LICENSE
get ethz-spylab/agentdojo agentdojo 089ed468cf3ed0322acc66b0211f26d9d90dbf60 src/agentdojo/default_suites LICENSE README.md
get ShishirPatil/gorilla gorilla 6ea57973c7a6097fd7c5915698c54c17c5b1b6c8 berkeley-function-call-leaderboard/bfcl_eval/data LICENSE
mkdir -p "$RAW/../raw_unz/ji"; unzip -qo "$RAW/jobinterview/data.zip" data.json -d "$RAW/../raw_unz/ji"
(cd "$RAW" && find . -type f -not -path '*/.git/*' | sort | xargs -d '\n' sha256sum) > "$RAW/../raw_sha256.txt"
echo "checksums -> $RAW/../raw_sha256.txt"

# Dataset research package

Inspected 21-22 December 2026. No models were trained, and nothing was purchased or accessed through a paid API.

**Scope note.** The assignment said "each assigned dataset", but no list was attached. I selected 34 candidates from the capabilities named in the brief. Send your own list if you have one, and the same scripts can be extended to it.

| File | Use it to |
|---|---|
| `DATASET_CATALOG.csv` | Compare all 34 datasets and their recommendations |
| `DATASET_INSPECTION_REPORT.md` | See what the actual records contain |
| `DATASET_LICENSES.md` | Check data and code licenses separately |
| `DATA_GAP_ANALYSIS.md` | Decide what you must collect yourselves |
| `DATA_PREPARATION_PLAN.md` | Clean, split and validate the approved data |
| `DATASET_SAMPLES/` | Read a few records; every change is in `TRANSFORMATIONS.json` |
| `inspection_output/` | Measured numbers, original file checksums, split manifests |

## Reproduce

Needs git, unzip and Python 3. No Python packages are required.

```bash
bash scripts/00_fetch.sh raw                                   # pinned commits, about 350 MB
python3 -I scripts/inspect_datasets.py raw metrics.json
python3 -I scripts/propose_splits.py raw split_manifests
python3 -I scripts/make_samples.py raw samples
```

I ran this from an empty folder. The metrics, manifests and samples were byte-identical to the delivered ones.
Originals are only read. `inspection_output/raw_sha256.txt` lets you confirm they are unchanged.
The raw Job Interview file contains Mechanical Turk worker IDs, so do not share or commit `raw/` or `raw_unz/`.

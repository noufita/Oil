# Handover

An interactive page that explains the existing system with real records, real model answers and the source code.

```bash
python3 -m http.server 8000 -d docs/handover
```

Open http://localhost:8000. The page reads `data.json`, so opening the file directly from disk does not work.

| File | Role |
|---|---|
| `index.html` | The page. Built by `scripts/experiments/handover_page.py` from `index.template.html` and `page_text.json` |
| `data.json` | Scores, inputs, outputs and code excerpts. Built by `scripts/experiments/handover_data.py` from the recorded answers |
| `samples.json` | Records before and after processing. Built by `scripts/experiments/handover_samples.py`; needs `datasets/raw` |

All model answers are in `experiments/baselines_v1/raw/`. Scores are in `experiments/baselines_v1/results.json`.

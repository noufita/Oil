# Oil

Professional Multi-Agent Dataset (PMAD) V1, pilot. Data for agents that represent people in recruitment and hackathon team formation.

Start with [`datasets/DATASET_READINESS_REPORT.md`](datasets/DATASET_READINESS_REPORT.md): what is ready, what is not, and why.

| Need | File |
|---|---|
| How it works, real model results and failures | [`docs/handover/README.md`](docs/handover/README.md) |
| Annotation packages for each member | [`datasets/review_queue/packages_v1_1/README.md`](datasets/review_queue/packages_v1_1/README.md) |
| What the data is | [`datasets/DATASET_CARD.md`](datasets/DATASET_CARD.md) |
| Your next task | [`datasets/TEAM_TASK_ALLOCATION.md`](datasets/TEAM_TASK_ALLOCATION.md) |
| The earlier inspection work | [`datasets/previous_work/README.md`](datasets/previous_work/README.md) |
| Load data for training | [`datasets/TRAINING_DATA_EXPORT_GUIDE.md`](datasets/TRAINING_DATA_EXPORT_GUIDE.md) |
| Label data | [`datasets/HUMAN_ANNOTATION_GUIDE.md`](datasets/HUMAN_ANNOTATION_GUIDE.md) |
| Licences | [`datasets/DATASET_LICENSES.md`](datasets/DATASET_LICENSES.md) |
| All sources, including blocked ones | [`datasets/DATASET_CATALOG.csv`](datasets/DATASET_CATALOG.csv) |

Rebuild from upstream:

```bash
pip install -r requirements.txt
```

```bash
python scripts/run_pipeline.py --download
```

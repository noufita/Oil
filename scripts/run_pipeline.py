"""Rebuild everything from datasets/raw. Network is needed only with --download.

  python scripts/run_pipeline.py [--download]"""
import subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parent
STAGES = [["preprocess/esco.py"], ["preprocess/skillspan.py", "preprocess/negotiation.py", "preprocess/external.py", "generate/entities.py"],
          ["generate/matching_teams.py", "generate/decisions.py", "generate/tools.py", "generate/scenarios.py", "generate/arabic_drafts.py", "validate/build_schemas.py"],
          ["generate/evaluation.py", "export/export_all.py", "generate/review_package.py"], ["validate/validate_all.py"], ["export/build_reports.py"]]
if "--download" in sys.argv: STAGES[:0] = [["download/fetch_sources.py"], ["download/fetch_esco_arabic.py"], ["download/fetch_sources.py", "--checksums-only"]]
for st in STAGES:
    t = time.time(); ps = [(s, subprocess.Popen([sys.executable, str(R / s), *(st[1:] if st[-1].startswith("--") else [])], stdout=subprocess.DEVNULL if len(st) > 1 else None)) for s in st if not s.startswith("--")]  # stages share no output files
    bad = [s for s, p in ps if p.wait()]
    print(f"{time.time() - t:5.1f}s  {' '.join(st)}", flush=True)
    if bad: sys.exit(f"failed: {bad}")

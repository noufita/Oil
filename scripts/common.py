"""Shared helpers for the Professional Multi-Agent Dataset (PMAD) pipeline."""
import gzip, hashlib, json, os, random, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DS = ROOT / "datasets"
RAW, INTERIM, PROCESSED = DS / "raw", DS / "interim", DS / "processed"
RESTRICTED, REFERENCE, EVAL = DS / "restricted", DS / "reference", DS / "evaluation"
MANIFESTS, SCHEMAS, SAMPLES, REPORTS = DS / "manifests", DS / "schemas", DS / "samples", DS / "reports"
VERSION = "1.0.0-pilot"
SEED = 20261221

COLLECTIONS = {
    "D01": "professional_identity_and_skills", "D02": "opportunities_and_requirements",
    "D03": "recruitment_matching", "D04": "team_formation", "D05": "owner_mandates_and_alignment",
    "D06": "communication_and_negotiation", "D07": "planning_and_tool_calling",
    "D08": "memory_and_relationships", "D09": "autonomous_multi_agent", "D10": "independent_evaluation",
}


PREV = DS / "previous_work/agent-dataset-research/inspection_output"


def prev_split(name):
    """Team split manifest from the earlier work: item id -> split. These manifests decide the splits."""
    return {str(i): sp for sp, ids in json.loads((PREV / f"split_manifests/{name}.json").read_text()).items() for i in ids}


def cdir(code):
    return PROCESSED / f"{code}_{COLLECTIONS[code]}"


def registry():
    return {s["source_id"]: s for s in json.loads((MANIFESTS / "source_registry.json").read_text())["sources"]}


def provenance(source_id, original_id, split, *, origin, annotation, status="automated_checks_passed",
               transformations=(), training_eligible=None, exclusion_reason=None):
    """Provenance block carried by every record. training_eligible can only narrow the licence decision."""
    s = registry_cached()[source_id]
    allowed = s["decision"] == "allow_training"
    elig = allowed if training_eligible is None else (allowed and training_eligible)
    return {
        "source": source_id, "source_url": s["url"], "dataset_version": s["version"], "revision": s["revision"],
        "original_id": str(original_id), "license": s["license_data"], "attribution": s["attribution"],
        "data_origin": origin, "annotation_method": annotation, "validation_status": status,
        "split": split, "transformations": list(transformations),
        "training_eligible": bool(elig and split == "train"), "exclusion_reason": exclusion_reason,
    }


_REG = None


def registry_cached():
    global _REG
    if _REG is None:
        _REG = registry()
    return _REG


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    if path.suffix == ".gz":  # mtime=0 and empty filename keep the bytes reproducible
        with open(path, "wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as f:
            for r in rows:
                f.write((json.dumps(r, ensure_ascii=False, sort_keys=False) + "\n").encode()); n += 1
    else:
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n"); n += 1
    return n


def read_jsonl(path):
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def write_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def hid(prefix, *parts, n=12):
    return f"{prefix}_{hashlib.sha256('|'.join(map(str, parts)).encode()).hexdigest()[:n]}"


def rng(*parts):
    return random.Random(f"{SEED}|" + "|".join(map(str, parts)))


def norm(t):
    t = unicodedata.normalize("NFKC", t).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t)).strip()


PII = [
    ("<EMAIL>", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("<URL>", re.compile(r"https?://\S+|www\.\S+")),
    ("<PHONE>", re.compile(r"(?<!\w)(?:\+\d{1,3}[\s-]?)?(?:\(\d{2,4}\)[\s-]?)?\d{3,4}[\s-]\d{3}[\s-]?\d{3,4}(?!\w)")),
    ("<WORKER_ID>", re.compile(r"\bA(?=[A-Z0-9]*\d)[A-Z0-9]{11,13}\b")),
]


def scrub(text):
    hits = 0
    for tag, rx in PII:
        text, n = rx.subn(tag, text); hits += n
    return text, hits

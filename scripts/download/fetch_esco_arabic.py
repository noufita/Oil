"""Arabic labels for every ESCO v1.1.1 skill and occupation, from the Commission's public web-service API.

  python scripts/download/fetch_esco_arabic.py
Writes datasets/raw/esco_arabic_api/labels_ar.jsonl (read-only). Three connections at most. Needs esco_tabiya first."""
import csv, json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import RAW
csv.field_size_limit(10**9)
API, SRC, OUT = "https://ec.europa.eu/esco/api/resource/", RAW / "esco_tabiya/tabiya-esco-v1.1.1/csv", RAW / "esco_arabic_api"


def batch(job):
    kind, uris = job
    q = urllib.parse.urlencode([("uris", u) for u in uris] + [("language", "ar"), ("selectedVersion", "v1.1.1")])
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + kind + "?" + q, headers={"User-Agent": "dataset-fetch/1.0", "Accept": "application/json"}), timeout=90) as r:
                d = json.load(r)["_embedded"]
            return [dict(uri=u, kind=kind, title=x.get("title"), preferred_ar=(x.get("preferredLabel") or {}).get("ar"), preferred_en=(x.get("preferredLabel") or {}).get("en"),
                         alternative_ar=(x.get("alternativeLabel") or {}).get("ar") or [], description_ar=((x.get("description") or {}).get("ar") or {}).get("literal"),
                         description_en=((x.get("description") or {}).get("en") or {}).get("literal")) for u, x in d.items()]
        except (OSError, ValueError) as e:
            if i == 4: raise
            time.sleep(2 ** i)


def main():
    if OUT.exists(): return print("esco_arabic_api already_present")
    jobs = []
    for f, k in (("skills.csv", "skill"), ("occupations.csv", "occupation")):
        U = sorted({r["ORIGINURI"] for r in csv.DictReader(open(SRC / f, encoding="utf-8"))})
        jobs += [(k, U[i:i + 25]) for i in range(0, len(U), 25)]
    with ThreadPoolExecutor(3) as ex: rows = [r for b in ex.map(batch, jobs) for r in b]
    tmp = RAW / ".partial_esco_arabic"; tmp.mkdir(parents=True, exist_ok=True); p = tmp / "labels_ar.jsonl"
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"); p.chmod(0o444); tmp.rename(OUT)
    print(len(rows), "concepts of", sum(len(u) for _, u in jobs))


if __name__ == "__main__": main()

"""Fetch every reachable source at its pinned revision into datasets/raw/<source_id>/ (read-only).

  python scripts/download/fetch_sources.py            # everything
  python scripts/download/fetch_sources.py ami onet   # selected sources
Never overwrites an existing raw directory. Blocked hosts are recorded in reports/access_log.json, not worked around.
"""
import datetime, glob, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import RAW, REPORTS, registry, sha256_file, write_json

UA = {"User-Agent": "dataset-fetch/1.0"}
TEXT_ONLY = re.compile(r"\.(wav|mp3|mp4|avi|flac|mov|mkv|sph|rm|m4a|png|jpe?g)$", re.I)


def get(url, dest=None, timeout=120):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        if dest is None:
            return r.read()
        with open(dest, "wb") as f:
            shutil.copyfileobj(r, f)


def retry(url, dest):
    for i in range(4):
        try: return get(url, dest)
        except OSError:
            if i == 3: raise
            time.sleep(3 * 2 ** i)


def github(s, out):
    repo, paths = s["fetch"]["repo"], s["fetch"]["paths"]
    env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"}
    with tempfile.TemporaryDirectory() as t:
        g = lambda *a: subprocess.run(["git", "-C", t, *a], check=True, capture_output=True, text=True, env=env, timeout=500)
        g("init", "-q"); g("remote", "add", "origin", f"https://github.com/{repo}")
        g("sparse-checkout", "set", "--no-cone", *["/" + p for p in paths])
        g("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", s["revision"])
        g("checkout", "-q", "FETCH_HEAD")
        shutil.rmtree(Path(t) / ".git")
        shutil.copytree(t, out, dirs_exist_ok=True)


def zenodo(s, out):
    rec = json.loads(get(f"https://zenodo.org/api/records/{s['fetch']['record']}"))
    write_json(out / "_zenodo_record.json", rec)
    print(s["source_id"], "version", rec["metadata"].get("version"), "licence", rec["metadata"].get("license"))
    for f in rec["files"]:
        if not TEXT_ONLY.search(f["key"]):
            retry(f["links"]["self"], out / Path(f["key"]).name)


def hf(s, out):
    repo = s["fetch"]["repo"]
    info = json.loads(get(f"https://huggingface.co/api/datasets/{repo}"))
    write_json(out / "_hf_info.json", info)
    for f in info["siblings"]:
        n = f["rfilename"]
        if n.endswith((".md", ".json", ".jsonl", ".csv", ".tsv", ".txt")):
            (out / n).parent.mkdir(parents=True, exist_ok=True)
            get(f"https://huggingface.co/datasets/{repo}/resolve/{info['sha']}/{n}", out / n)


def dataverse(s, out):
    f = s["fetch"]
    meta = json.loads(get(f"{f['host']}/api/datasets/:persistentId/?persistentId={f['doi']}"))
    write_json(out / "_dataverse_record.json", meta)
    for x in meta["data"]["latestVersion"]["files"]:
        df = x["dataFile"]
        if not TEXT_ONLY.search(df["filename"]) and df["filesize"] < 200e6 and not x.get("restricted"):
            get(f"{f['host']}/api/access/datafile/{df['id']}", out / Path(df["filename"]).name)


def onet(s, out):
    page = get("https://www.onetcenter.org/database.html").decode("utf-8", "replace")
    (out / "database.html").write_text(page)
    zips = sorted(set(re.findall(r"/dl_files/database/db_[\d_]+_(?:text|tsv|csv|excel)\.zip", page)))
    zips.sort(key=lambda z: z.endswith("_excel.zip"))   # plain text first
    if not zips:
        raise RuntimeError("no database zip link found on the O*NET database page")
    get("https://www.onetcenter.org" + zips[0], out / Path(zips[0]).name)


def url(s, out):
    for u in s["fetch"]["urls"]:
        get(u, out / u.rsplit("/", 1)[1])


KINDS = dict(github=github, zenodo=zenodo, hf=hf, dataverse=dataverse, onet=onet, url=url)


def run(s):
    out = RAW / s["source_id"]
    kind = s["fetch"]["kind"]
    if kind not in KINDS:
        return s["source_id"], "manual_or_not_applicable", s.get("blocker", s.get("notes", ""))
    if out.exists():
        return s["source_id"], "already_present", ""
    tmp = RAW / f".partial_{s['source_id']}"
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    try:
        KINDS[kind](s, tmp)
    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return s["source_id"], "failed", (getattr(e, "stderr", None) or str(e))[-400:]
    tmp.rename(out)
    for p in out.rglob("*"):
        if p.is_file():
            p.chmod(0o444)
    return s["source_id"], "downloaded", ""


def main():
    want = set(sys.argv[1:])
    srcs = [s for s in registry().values() if not want or s["source_id"] in want]
    if "--checksums-only" in want: srcs = []
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(run, srcs))
    for r in res:
        print(*r, sep=" | ")
    log = REPORTS / "access_log.json"
    old = json.loads(log.read_text()) if log.exists() else {}
    now = datetime.date.today().isoformat()
    for sid, st, msg in res:
        if st == "already_present" and sid in old:
            continue
        old[sid] = dict(status=st, detail=msg, date=now)
    write_json(log, old)
    sums = {str(p.relative_to(RAW)): dict(sha256=sha256_file(p), bytes=p.stat().st_size)
            for p in sorted(RAW.rglob("*")) if p.is_file() and not p.name.startswith(".")}
    write_json(RAW.parent / "manifests" / "raw_checksums.json", sums)
    print(len(sums), "raw files,", sum(v["bytes"] for v in sums.values()) // 1_000_000, "MB")


if __name__ == "__main__":
    main()

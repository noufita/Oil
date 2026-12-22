"""Client for a local llama-server (OpenAI-compatible). Every raw output is logged; reruns read the log, so scoring is repeatable offline.

No remote or paid API is used. Decoding is greedy and constrained to a JSON schema. Hidden reasoning is switched off."""
import hashlib, json, os, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EXP = Path(__file__).resolve().parents[2] / "experiments/baselines_v1"


class LLM:
    def __init__(s, name, url="http://127.0.0.1:8099", workers=8, offline=None):
        s.name, s.url, s.workers = name, url, workers; s.log = EXP / f"raw/{name}.jsonl"; s.lock = threading.Lock(); s.missing = 0
        s.offline = os.environ.get("LLM_OFFLINE") == "1" if offline is None else offline
        s.cache = {r["key"]: r for r in map(json.loads, open(s.log, encoding="utf-8"))} if s.log.exists() else {}

    def __call__(s, task, item, system, user, schema, max_tokens=160):
        body = dict(messages=[dict(role="system", content=system), dict(role="user", content=user)], temperature=0, seed=0, max_tokens=max_tokens,
                    chat_template_kwargs=dict(enable_thinking=False), response_format=dict(type="json_schema", json_schema=dict(name="out", schema=schema)), cache_prompt=True)
        key = hashlib.sha256(json.dumps([s.name, body["messages"], schema, max_tokens], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24]
        if key not in s.cache:
            if s.offline: raise RuntimeError(f"no logged output for {task}/{item}")
            t = time.time(); q = urllib.request.Request(s.url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=900).read())
            row = dict(key=key, task=task, item=item, text=r["choices"][0]["message"]["content"], finish=r["choices"][0]["finish_reason"], prompt_tokens=r["usage"]["prompt_tokens"], completion_tokens=r["usage"]["completion_tokens"], seconds=round(time.time() - t, 2))
            with s.lock:
                s.cache[key] = row; s.log.parent.mkdir(parents=True, exist_ok=True)
                with open(s.log, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
        try: return json.loads(s.cache[key]["text"])
        except json.JSONDecodeError: return None  # cut off at max_tokens: scored as a failed output, never repaired

    def map(s, f, xs):
        with ThreadPoolExecutor(s.workers) as p: return list(p.map(f, xs))

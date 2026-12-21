"""MinHash near-duplicate detection shared by the split and validation steps."""
from datasketch import MinHash, MinHashLSH
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import norm


def shingles(text, k=3):
    w = norm(text).split()
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))} if w else set()


def _mh(sh, perm=64):
    m = MinHash(num_perm=perm, seed=1)
    m.update_batch([s.encode() for s in sh])
    return m


def cross_matches(reference, query, threshold=0.8, k=3, min_tokens=0):
    """Return {query_id: (reference_id, exact_jaccard)} for query texts near-duplicating any reference text."""
    lsh, sh = MinHashLSH(threshold=max(0.5, threshold - 0.15), num_perm=64), {}
    for i, t in reference.items():
        s = shingles(t, k)
        if s and len(norm(t).split()) >= min_tokens:
            sh[i] = s; lsh.insert(i, _mh(s))
    out = {}
    for i, t in query.items():
        s = shingles(t, k)
        if not s or len(norm(t).split()) < min_tokens:
            continue
        best = max(((len(s & sh[r]) / len(s | sh[r]), r) for r in lsh.query(_mh(s))), default=(0, None))
        if best[0] >= threshold:
            out[i] = (best[1], round(best[0], 3))
    return out

"""SkillSpan -> D01 sentence-level skill spans and D02 posting-level extraction records.

Official train/dev/test partitions are preserved. Train rows duplicating dev/test, and dev rows duplicating test,
stay in the file but are flagged and blocked from training.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "split"))
from common import *
from neardup import cross_matches
SRC = RAW / "skillspan/data/json"


def spans(tags, label):
    out, st, repaired = [], None, 0
    for i, t in enumerate([*tags, "O"]):
        if t.startswith("I") and st is None:
            st = i; repaired += 1
        elif t.startswith("B") or t == "O":
            if st is not None:
                out.append((st, i, label))
            st = i if t.startswith("B") else None
    return out, repaired


def prev_split_ids():
    m = json.loads((PREV / "split_manifests/skillspan_dedup_line_numbers.json").read_text()); return {f"{s}-{i}" for s, v in m.items() for i in v}


def main():
    skills = read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz")
    lab = defaultdict(set)
    for s in skills:
        for l in [s["label"], *s["alt_labels"]]:
            lab[norm(l)].add(s["skill_id"])
    data = {}
    for sp in ("train", "dev", "test"):
        for i, r in enumerate(json.loads(l) for l in open(SRC / f"{sp}.json", encoding="utf-8")):
            data[f"{sp}-{i}"] = dict(r, split=sp)
    text = {k: " ".join(r["tokens"]) for k, r in data.items()}
    of = lambda sp: {k: t for k, t in text.items() if data[k]["split"] == sp}
    # Exact duplicates of any length count. Near duplicates need at least 6 tokens to be meaningful.
    dup = {}
    for low, highs in (("train", ("dev", "test")), ("dev", ("test",))):
        ref = {k: t for h in highs for k, t in of(h).items()}
        exact = defaultdict(list)
        for k, t in ref.items():
            exact[norm(t)].append(k)
        for k, t in of(low).items():
            if norm(t) in exact:
                dup[k] = (exact[norm(t)][0], 1.0)
        for k, v in cross_matches(ref, of(low), 0.8, min_tokens=6).items():
            dup.setdefault(k, v)
    manifest = prev_split_ids()
    rows, posts, stats = [], defaultdict(list), Counter()
    for k, r in data.items():
        a, ra = spans(r["tags_skill"], "skill"); b, rb = spans(r["tags_knowledge"], "knowledge")
        stats["bio_repairs"] += ra + rb
        out = []
        for s, e, l in a + b:
            t = " ".join(r["tokens"][s:e]); c = sorted(lab.get(norm(t), ()))
            stats["spans"] += 1; stats["spans_with_exact_esco_label"] += bool(c)
            out.append(dict(start=s, end=e, label=l, text=t, esco_candidates=c, esco_method="exact_label_match" if c else None,
                            esco_status="rule_derived_unreviewed" if c else "no_candidate"))
        oid = hid("opp", "skillspan", r["split"], r["source"], r["idx"])
        d = k in dup; keep = k in manifest
        row = dict(record_id=hid("skspan", k), collection="D01", task="skill_span_extraction", language="en", opportunity_id=oid,
            source_subset=r["source"], tokens=r["tokens"], tags_skill=r["tags_skill"], tags_knowledge=r["tags_knowledge"], spans=out,
            duplicate_of=hid("skspan", dup[k][0]) if d else None,
            provenance=provenance("skillspan", k, r["split"], origin="real_human_data", annotation="human_expert_span_annotation",
                transformations=["bio_to_spans", "esco_exact_label_lookup"], training_eligible=keep and not d,
                exclusion_reason="cross_split_duplicate" if d else None if keep else "removed_by_team_dedup_manifest"))
        rows.append(row); posts[(r["split"], r["source"], r["idx"], oid)].append(row)
        stats[f"flagged_{r['split']}"] += d
    n1 = write_jsonl(cdir("D01") / "skillspan_sentences.jsonl.gz", rows)
    recs = []
    for (sp, src, idx, oid), rs in posts.items():
        share = sum(bool(r["duplicate_of"]) for r in rs) / len(rs)
        gather = lambda l: list(dict.fromkeys(s["text"] for r in rs for s in r["spans"] if s["label"] == l))
        recs.append(dict(record_id=hid("oppx", oid), collection="D02", task="opportunity_extraction", language="en", opportunity_id=oid,
            opportunity_type="job", text="\n".join(" ".join(r["tokens"]) for r in rs),
            labels=dict(skills=gather("skill"), knowledge=gather("knowledge")),
            unlabelled_fields=["required_vs_preferred", "role", "eligibility", "availability", "deadline", "experience"],
            provenance=provenance("skillspan", f"{sp}/{src}/{idx}", sp, origin="real_human_data", annotation="human_expert_span_annotation",
                transformations=["sentences_joined_by_posting", "unique_spans"], training_eligible=share < 0.2,
                exclusion_reason=f"{share:.0%} of sentences duplicate a later split" if share >= 0.2 else None)))
    n2 = write_jsonl(cdir("D02") / "skillspan_postings.jsonl.gz", recs)
    stats["postings"] = n2; stats["postings_flagged"] = sum(bool(r["provenance"]["exclusion_reason"]) for r in recs)
    write_json(REPORTS / "prep_skillspan.json", dict(stats)); print("skillspan", n1, dict(stats))


if __name__ == "__main__":
    main()

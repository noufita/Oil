"""ESCO v1.1.1 -> reference taxonomy, label index, D01 skill-normalisation pairs, D03 occupation-skill relevance."""
import csv, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
csv.field_size_limit(10**9)
SRC = RAW / "esco_tabiya/tabiya-esco-v1.1.1/csv"


def load():
    rd = lambda n: list(csv.DictReader(open(SRC / n, encoding="utf-8")))
    alts = lambda s: sorted({a.strip() for a in re.split(r"[\n|]", s or "") if a.strip()})
    uid = lambda u: u.rsplit("/", 1)[1]
    skills = {s["ID"]: dict(skill_id="esco:" + uid(s["ORIGINURI"]), uri=s["ORIGINURI"], label=s["PREFERREDLABEL"].strip(),
              alt_labels=alts(s["ALTLABELS"]), skill_type=s["SKILLTYPE"] or None, reuse_level=s["REUSELEVEL"] or None,
              description=s["DESCRIPTION"].strip()) for s in rd("skills.csv")}
    occ = {o["ID"]: dict(occupation_id="esco:" + uid(o["ORIGINURI"]), uri=o["ORIGINURI"], isco_group=o["ISCOGROUPCODE"], code=o["CODE"],
           label=o["PREFERREDLABEL"].strip(), alt_labels=alts(o["ALTLABELS"]), description=o["DESCRIPTION"].strip(),
           essential=[], optional=[]) for o in rd("occupations.csv")}
    for r in rd("occupation_skill_relations.csv"):
        occ[r["OCCUPATIONID"]][r["RELATIONTYPE"]].append(skills[r["SKILLID"]]["skill_id"])
    return list(skills.values()), list(occ.values())


def bucket(key, dev=0.1, test=0.1):
    x = int(hashlib.sha256(f"{SEED}|{key}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "test" if x < test else "dev" if x < test + dev else "train"


def main():
    skills, occ = load()
    write_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz", skills)
    write_jsonl(REFERENCE / "esco_v1.1.1/occupations.jsonl.gz", occ)
    # A label shared by several concepts cannot be a single-answer normalisation target.
    owners = defaultdict(set)
    for s in skills:
        for l in [s["label"], *s["alt_labels"]]:
            owners[norm(l)].add(s["skill_id"])
    rows, ambiguous = [], 0
    for s in skills:
        sp = bucket(s["skill_id"])
        for i, a in enumerate(s["alt_labels"]):
            if norm(a) == norm(s["label"]) or not norm(a):
                continue
            amb = len(owners[norm(a)]) > 1; ambiguous += amb
            rows.append(dict(record_id=hid("norm", s["skill_id"], a), collection="D01", task="skill_normalization", language="en",
                mention=a, skill_id=s["skill_id"], skill_label=s["label"], candidate_skill_ids=sorted(owners[norm(a)]), ambiguous=amb,
                provenance=provenance("esco_tabiya", f"{s['uri']}#alt{i}", sp, origin="real_world_taxonomy", annotation="official_taxonomy_editors",
                    transformations=["alt_label_to_concept_pair", "split_by_skill_concept"], training_eligible=not amb,
                    exclusion_reason="ambiguous_label" if amb else None)))
    n1 = write_jsonl(cdir("D01") / "esco_skill_normalization.jsonl.gz", rows)
    rel = []
    for o in occ:
        if not o["essential"]:
            continue
        sp = bucket("isco" + o["isco_group"])  # siblings in one ISCO unit group stay together
        rel.append(dict(record_id=hid("occrel", o["occupation_id"]), collection="D03", task="occupation_skill_relevance", language="en",
            query_id=o["occupation_id"], query=o["label"], query_aliases=o["alt_labels"], isco_group=o["isco_group"],
            essential_skill_ids=sorted(o["essential"]), optional_skill_ids=sorted(o["optional"]),
            relevance_scale={"2": "essential", "1": "optional", "0": "not listed (unjudged)"},
            provenance=provenance("esco_tabiya", o["uri"], sp, origin="real_world_taxonomy", annotation="official_taxonomy_editors",
                transformations=["relation_grouping", "split_by_isco_unit_group"])))
    n2 = write_jsonl(cdir("D03") / "esco_occupation_skill_relevance.jsonl.gz", rel)
    print("esco skills", len(skills), "occupations", len(occ), "norm pairs", n1, "ambiguous", ambiguous, "occ-rel", n2)


if __name__ == "__main__":
    main()

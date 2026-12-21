"""Check private family files WITHOUT printing their content. Prints file names, pass/fail, field names and a SHA-256 commitment.

  python scripts/validate/validate_private_submission.py /path/outside/the/repo
Keep the files outside this repository. Publish only the hashes."""
import json, sys
from pathlib import Path
from jsonschema import Draft202012Validator
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ROOT, SCHEMAS, sha256_file

d = Path(sys.argv[1]).resolve()
if ROOT in d.parents or d == ROOT: sys.exit("Move the private files outside the repository first.")
V = Draft202012Validator(json.loads((SCHEMAS / "private_scenario_family.schema.json").read_text())); ok = 0; codes = []
for p in sorted(d.glob("*.json")):
    x = json.loads(p.read_text(encoding="utf-8")); e = [("/".join(map(str, z.path)) or "(top level)") + f" [{z.validator}]" for z in V.iter_errors(x)]
    if not e and x["author_initials"] == x["reviewer_initials"]: e = ["reviewer must differ from author"]
    if not e and {y["event_order"] for y in x["expected_actions"]} - {y["order"] for y in x["events"]}: e = ["expected_actions refer to an unknown event"]
    ok += not e; codes.append(x.get("family_code")); print("PASS" if not e else "FAIL", p.name, sha256_file(p), *e)
done = ok == 10 and len(set(codes)) == 10
print(f"{ok}/10 valid families.", "Package complete." if done else "Package NOT complete."); sys.exit(not done)

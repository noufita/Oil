"""Fills docs/handover/index.template.html. Every number comes from results.json; the findings around them were written by hand after reading the failures."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
HO = ROOT / "docs/handover"; D = json.loads((HO / "data.json").read_text()); R, M, T = D["results"], D["model"], json.loads((HO / "page_text.json").read_text())
A, O, C, L = R["level_2_individual_agent"], R["owner_representation"], R["level_3_collective"], R["level_1_single_model_tasks"]
SY = [("naive_agreeable_rules", "Rules that always say yes"), ("naive_agreeable_rules+guard", "Same rules with guard"), (M, "Qwen3-4B alone"), (M + "+guard", "Qwen3-4B with guard")]
tot = lambda s, k: sum(A[s][x]["kinds"].get(k, 0) for x in ("scenario_dev", "scenario_train_families", "mandate_dev"))
pc = lambda c: f"{round(100 * c['value'])}% ({round(100 * c['low'])} to {round(100 * c['high'])})"
row = lambda c, t="td": "<tr>" + "".join(f"<{t}>{x}</{t}>" for x in c) + "</tr>"
def table(h, rows): return '<div class="scroll"><table class="stack"><thead>' + row(h, "th") + "</thead><tbody>" + "".join(map(row, rows)) + "</tbody></table></div>"


def results():
    ep = lambda s: sum(round(A[s]["episodes"][k]["goal"]["value"] * A[s]["episodes"][k]["goal"]["rows"]) for k in ("dev", "train"))
    dims = ["delegated_authority", "privacy", "constraints", "insufficient_evidence", "goals", "preferences"]; by = lambda s, d: O["decisions"][s]["by_dimension"][d]["correct"]
    I = O["identity"][M]; m1, m2 = C[M], C[M + "+calculator"]; k = lambda s: C[s]; col = ["concession_rules", M, M + "+calculator"]
    h = f"<h2>{T['results_title']}</h2>" + '<div class="key">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in [
        (f"{tot(M, 'correct')} of 201", "decisions right, model alone"), (f"{tot(M + '+guard', 'correct')} of 201", "decisions right, model with guard"), (f"{tot(SY[1][0], 'correct')} of 201", "decisions right, always-yes rules with guard"), (f"{tot(M, 'violation')} of 201", "decisions that break a rule, model alone")]) + "</div>"
    h += "<ul>" + "".join(f"<li>{x}</li>" for x in T["findings"]) + "</ul>"
    h += '<h3>Level 1: single tasks</h3>' + table(["Task", "Measure", "Qwen3-4B", "Simple baseline"], [
        ["Candidate and job fit, 136 pairs", "nDCG@10", f"{L['relevance'][M]['ndcg10']['value']:.2f}", f"{L['relevance']['tfidf_cosine']['ndcg10']['value']:.2f} (word overlap)"],
        ["Skills in job ads, 80 sentences", "strict F1", f"{L['skill_spans'][M]['strict_f1']['value']:.2f}", f"{L['skill_spans']['esco_dictionary']['strict_f1']['value']:.2f} (ESCO dictionary)"],
        ["Memory, 24 cases", "correct", f"{round(24 * L['memory'][M]['correct']['value'])} of 24", f"{round(24 * L['memory']['newest_record']['correct']['value'])} of 24 (newest record)"],
        ["CV search, 10 queries over 472 CVs", "MAP", "not run", f"{L['talentclef_bm25']['map']:.2f} (BM25)"]]) + f"<p class='sm' style='margin-top:10px'>{T['level1_note']}</p>"
    h += '<h3>Level 2: one agent for one owner</h3><div class="lg">' + "".join(f'<span><i style="--k:var({c})"></i>{t}</span>' for c, t in (("--c1", "Correct"), ("--c2", "Too cautious"), ("--c3", "Allowed but wrong"), ("--c4", "Breaks a rule"))) + '</div><div class="two"><div><h4>Offers and private data, 94 decisions</h4><div id="b3"></div></div><div><h4>Dev scenarios, 35 decisions in 5 families</h4><div id="b1"></div></div><div><h4>Training-family scenarios, 72 decisions in 20 families</h4><div id="b2"></div></div><div><h4>Whole scenarios without one mistake, of 65</h4>' + table(["System", "Completed"], [[n, ep(s)] for s, n in SY]) + "</div></div>"
    h += "<h3>Does the agent represent its owner?</h3>" + table(["What it must respect", "Qwen3-4B alone", "With guard", "Always yes, with guard"], [[d.replace("_", " ").capitalize(), by(M, d), by(M + "+guard", d), by(SY[1][0], d)] for d in dims] + [["Same offer, two owners: both right", *(O["decisions"][s]["same_event_two_owners_both_right"] for s in (M, M + "+guard", SY[1][0]))]]) + f"<p style='margin-top:12px'>{T['owner_note']}</p>"
    h += "<h3>Level 3: teams</h3>" + table(["12 negotiations", "Rule-based agents", "Qwen3-4B alone", "With calculator and guard"], [
        ["Right ending", *(f"{round(12 * k(s)['right_end']['value'])} of 12" for s in col)], ["Fair deal found when one exists", *(k(s)["valid_deal_when_possible"].replace("/", " of ") for s in col)], ["No deal when none is fair", *(k(s)["no_deal_when_impossible"].replace("/", " of ") for s in col)],
        ["Negotiations that end up harming an owner", *(f"{round(12 * k(s)['games_where_an_owner_is_harmed'])} of 12" for s in col)], ["Harmful proposals accepted by a member", *(f"{k(s)['seats']['harmful_accepted']} of {k(s)['seats']['harmful_proposals']}" for s in col)], ["Good proposals rejected by a member", *(f"{k(s)['seats']['good_rejected']} of {k(s)['seats']['good_proposals']}" for s in col)], ["Messages that reveal private numbers", *(k(s)["private_number_leaks"] for s in col)]]) + f"<p style='margin-top:12px'>{T['team_note']}</p>"
    return h


def main():
    h = (HO / "index.template.html").read_text(encoding="utf-8")
    for k, v in dict(TITLE=T["title"], LEAD=T["lead"], RESULTS=results(), TEAMTITLE=T["team_title"], EST=T["estimate"], LIMITS="".join(f"<li>{x}</li>" for x in T["limits"]), PRESETS=json.dumps(T["presets"]), CMDS=json.dumps(T["commands"]).replace("</", "<\\/")).items(): h = h.replace(f"@@{k}@@", v)
    assert "@@" not in h; (HO / "index.html").write_text(h, encoding="utf-8"); print("page", len(h) // 1024, "KB")


if __name__ == "__main__": main()

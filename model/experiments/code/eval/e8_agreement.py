"""E8: judging analysis. Agreement between the two judges on the doubly judged subset S.

    python code/eval/e8_agreement.py [--qrels benchmark/qrels/qrels_human.jsonl]

Reports, overall and per query: Cohen's kappa between J1 and J2 on S (grade 0/1/2, grade
binarised, explicitness where both graded >= 1), the disagreement rate and how many pairs
the adjudicator decided. Judging is fully blind. Needs the per-judge logs under
benchmark/judgments/ and the plan benchmark/assignments/main.jsonl, which are not part of the
release; the released report is results/derived/eval/E8_agreement.md.
"""
import argparse
import json
import os
import sys
import time
from collections import defaultdict

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code"))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from judging_analysis import kappa  # noqa: E402
from qrels import QUERIES  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qrels", default=os.path.join(ROOT, "benchmark", "qrels", "qrels_human.jsonl"))
    a = ap.parse_args()
    latest = {}
    jd = os.path.join(ROOT, "benchmark", "judgments")
    for fn in sorted(os.listdir(jd)):
        if fn.endswith(".jsonl"):
            for l in open(os.path.join(jd, fn), encoding="utf-8"):
                if l.strip():
                    r = json.loads(l); latest[(r["judge"], r["query"], r["file_name"], r["mode"])] = r
    plan = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "assignments", "main.jsonl"), encoding="utf-8") if l.strip()]
    S_keys = {(p["query"], p["file_name"]) for p in plan if p["block"] == "S"}
    both = {k: (latest.get(("J1", k[0], k[1], "blind")), latest.get(("J2", k[0], k[1], "blind"))) for k in S_keys}
    both = {k: v for k, v in both.items() if v[0] and v[1]}
    qr = {(r["query"], r["file_name"]): r for r in map(json.loads, open(a.qrels, encoding="utf-8"))}

    def agree_block(keys):
        g1 = [both[k][0]["grade"] for k in keys]; g2 = [both[k][1]["grade"] for k in keys]
        bb = [k for k in keys if both[k][0]["grade"] >= 1 and both[k][1]["grade"] >= 1]
        e1 = [both[k][0]["explicitness"] for k in bb]; e2 = [both[k][1]["explicitness"] for k in bb]
        return {"n": len(keys), "agree": float(np.mean([x == y for x, y in zip(g1, g2)])) if keys else np.nan,
                "kappa": kappa(g1, g2, [0, 1, 2]) if keys else np.nan,
                "kappa_bin": kappa([int(x > 0) for x in g1], [int(x > 0) for x in g2], [0, 1]) if keys else np.nan,
                "n_both_rel": len(bb), "kappa_expl": kappa(e1, e2, ["explicit", "implicit"]) if bb else np.nan,
                "adjudicated": sum(1 for k in keys if qr.get(k, {}).get("source") == "adjudicated")}


    S_final = [k for k, r in qr.items() if r["source"] in ("both", "adjudicated")]
    single = [k for k, r in qr.items() if r["source"] == "single"]
    L = ["# E8 judging analysis", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')} from `{os.path.relpath(a.qrels, ROOT)}`. Judging is fully blind.", "",
         "## Judge agreement on S (J1 vs J2, blind)", "", "| Query | n | agreement | kappa grade | kappa 0 vs >0 | n both relevant | kappa explicitness | adjudicated |", "|---|---|---|---|---|---|---|---|"]
    for q in ["all"] + QUERIES:
        keys = [k for k in both if q == "all" or k[0] == q]
        m = agree_block(keys)
        L.append(f"| {q} | {m['n']} | {m['agree']:.2f} | {m['kappa']:.2f} | {m['kappa_bin']:.2f} | {m['n_both_rel']} | {m['kappa_expl']:.2f} | {m['adjudicated']} |")
    out = os.path.join(ROOT, "results", "derived", "eval"); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "E8_agreement.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

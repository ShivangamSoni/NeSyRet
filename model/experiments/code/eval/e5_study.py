"""E5 human half: rates and agreement for the explanation study.

    python code/eval/e5_study.py

Reads benchmark/explain_study/pairs.jsonl and answers_<judge>.jsonl (latest answer per
judge and pair wins), joins the human qrels v1 grade for the pair (never shown to the
judges), and reports per question: the share of yes per judge, the share where both say
yes, Cohen's kappa between the judges, and the rates split by relevant versus non-relevant
memes, overall and per query. Writes results/derived/eval/E5_study.md.
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code"))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from judging_analysis import kappa  # noqa: E402
from qrels import load_qrels, QUERIES  # noqa: E402

D = os.path.join(ROOT, "benchmark", "explain_study")


def main():
    pairs = [json.loads(l) for l in open(os.path.join(D, "pairs.jsonl"), encoding="utf-8")]
    ans = {}
    for fn in sorted(os.listdir(D)):
        if fn.startswith("answers_") and fn.endswith(".jsonl"):
            for l in open(os.path.join(D, fn), encoding="utf-8"):
                if l.strip():
                    r = json.loads(l); ans[(r["judge"], r["query"], r["file_name"])] = r
    judges = sorted({k[0] for k in ans})
    grades, _, _ = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    rel = {(p["query"], p["file_name"]): grades.get((f"test/{p['file_name']}", p["query"]), 0) >= 1 for p in pairs}
    L = ["# E5 explanation study (human half)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}. {len(pairs)} pairs; judges {judges}; "
         f"answered: " + ", ".join(f"{j} {sum(1 for k in ans if k[0] == j)}" for j in judges) + ". Relevant pairs (qrels v1, never shown): "
         f"{sum(rel.values())}/{len(pairs)}.", ""]
    for qn, title in (("q1", "identifies the harmful concept"), ("q2", "supported by image and text"), ("q3", "explains relevance to the query")):
        L += [f"## {qn}: {title}", "", "| Subset | n both answered | " + " | ".join(f"{j} yes" for j in judges) + " | both yes | kappa |", "|---|---|" + "---|" * (len(judges) + 2)]
        for name, keys in (("all", [(p["query"], p["file_name"]) for p in pairs]),
                           ("relevant", [(p["query"], p["file_name"]) for p in pairs if rel[(p["query"], p["file_name"])]]),
                           ("non-relevant", [(p["query"], p["file_name"]) for p in pairs if not rel[(p["query"], p["file_name"])]])) + \
                          tuple((q, [(p["query"], p["file_name"]) for p in pairs if p["query"] == q]) for q in QUERIES):
            got = [k for k in keys if all((j,) + k in ans for j in judges)]
            if not got or len(judges) < 2:
                L.append(f"| {name} | {len(got)} | " + " | ".join("" for _ in judges) + " |  |  |"); continue
            v = {j: [ans[(j,) + k][qn] == "yes" for k in got] for j in judges}
            both = float(np.mean([all(v[j][i] for j in judges) for i in range(len(got))]))
            kp = kappa([int(x) for x in v[judges[0]]], [int(x) for x in v[judges[1]]], [0, 1]) if len(judges) == 2 else float("nan")
            L.append(f"| {name} | {len(got)} | " + " | ".join(f"{np.mean(v[j]):.2f}" for j in judges) + f" | {both:.2f} | {kp:.2f} |")
        L.append("")
    out = os.path.join(ROOT, "results", "derived", "eval", "E5_study.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"[E5 study] -> {out}")


if __name__ == "__main__":
    main()

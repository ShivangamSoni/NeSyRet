"""Combined report of the paraphrased-query evaluation (D-028) over the writers' files, and the paper table.

    python code/eval/query_routing_summary.py [--writers W1,W2]

Frozen router (query_router.Router defaults) applied once to every paraphrase and negative; nothing tuned.
The threshold sweep at the end is a post-hoc sensitivity analysis and is labelled as such: it shows what the
refusals are (right best match, low similarity) and is not the reported result.
Writes results/derived/eval/query_routing_summary.md and paper/tables/routing.tex.
"""
import argparse
import json
import os
import sys
import time
from collections import Counter

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from query_router import Router, QUERIES, QTEXT  # noqa: E402
import induce_rules  # noqa: E402
from qrels import load_qrels  # noqa: E402

REG = ["formal", "analyst", "example"]
GROUPS = ["other_harm", "benign", "near_miss"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", default="W1,W2")
    ap.add_argument("--scores", default=os.path.join(ROOT, "results", "raw", "scores", "mami_test", "gold_rules_both.npz"))
    ap.add_argument("--qrels", default=os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    a = ap.parse_args()
    grades, expl, _ = load_qrels(a.qrels)
    z = np.load(a.scores, allow_pickle=False); ids = [str(i) for i in z["ids"]]; S = z["scores"]

    def ndcg(q_true, q_routed):
        g = np.array([grades.get((i, q_true), 0) for i in ids]); imp = np.array([expl.get((i, q_true)) == "implicit" for i in ids])
        return induce_rules.M.all_metrics(g, S[:, QUERIES.index(q_routed)], imp)["ndcg@10"]

    fr = Router()
    raw = Router(min_cosine=-1, min_margin=-1)
    pos, neg = [], []
    for w in a.writers.split(","):
        P = json.load(open(os.path.join(ROOT, "benchmark", f"query_paraphrases_{w}.json"), encoding="utf-8"))
        N = json.load(open(os.path.join(ROOT, "benchmark", f"query_negatives_{w}.json"), encoding="utf-8"))
        for q in QUERIES:
            for reg in REG:
                t = P[q][reg]; rr = raw.route(t); pos.append({"writer": w, "truth": q, "register": reg, "text": t, "best": rr["best"], "cosine": rr["cosine"], "margin": rr["margin"]})
        for g in GROUPS:
            for t in N[g]:
                rr = raw.route(t); neg.append({"writer": w, "group": g, "text": t, "best": rr["best"], "cosine": rr["cosine"], "margin": rr["margin"]})

    def decide(r, mc, mm):
        return r["best"] if (r["cosine"] >= mc and r["margin"] >= mm) else None

    def block(rows, mc, mm, key, keys):
        out = []
        for k in keys + ["all"]:
            sub = [r for r in rows if k == "all" or r[key] == k]
            dec = [decide(r, mc, mm) for r in sub]
            right = sum(d == r["truth"] for d, r in zip(dec, sub)); ref = sum(d is None for d in dec); wrong = len(sub) - right - ref
            routed = np.mean([ndcg(r["truth"], d) if d else 0.0 for d, r in zip(dec, sub)]); oracle = np.mean([ndcg(r["truth"], r["truth"]) for r in sub])
            answered = right + wrong
            out.append((k, len(sub), right, ref, wrong, right / answered if answered else float("nan"), routed, oracle))
        return out

    def negblock(rows, mc, mm):
        out = []
        for g in GROUPS + ["all"]:
            sub = [r for r in rows if g == "all" or r["group"] == g]
            ref = sum(decide(r, mc, mm) is None for r in sub)
            out.append((g, len(sub), ref, [f"{r['best']} ({r['text'][:38]})" for r in sub if decide(r, mc, mm)]))
        return out

    mc, mm = fr.min_cosine, fr.min_margin
    L = ["# Paraphrased queries: combined report (D-028)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Writers {a.writers}: {len(pos)} paraphrases ({len(pos) // 12} per query), {len(neg)} negatives. "
         f"Frozen router: mpnet, definition + grade-2 criteria, refuse if cosine < {mc} or margin < {mm}. Scores: `{os.path.relpath(a.scores, ROOT)}`.", "",
         "## Frozen router, by register", "", "| Register | n | right | refused | misrouted | precision when answering | nDCG@10 routed (refused = 0) | nDCG@10 oracle |", "|---|---|---|---|---|---|---|---|"]
    by_reg = block(pos, mc, mm, "register", REG)
    L += [f"| {k} | {n} | {r} | {f} | {w} | {p:.2f} | {nd:.3f} | {od:.3f} |" for k, n, r, f, w, p, nd, od in by_reg]
    L += ["", "## Frozen router, by writer", "", "| Writer | n | right | refused | misrouted | precision when answering | nDCG@10 routed | nDCG@10 oracle |", "|---|---|---|---|---|---|---|---|"]
    by_w = block(pos, mc, mm, "writer", a.writers.split(","))
    L += [f"| {k} | {n} | {r} | {f} | {w} | {p:.2f} | {nd:.3f} | {od:.3f} |" for k, n, r, f, w, p, nd, od in by_w]
    conf = Counter((r["truth"], decide(r, mc, mm)) for r in pos if decide(r, mc, mm) not in (None, r["truth"]))
    L += ["", "Misroutes: " + ("; ".join(f"{a_}->{b} x{c}" for (a_, b), c in conf.most_common()) or "none")]
    refused = [r for r in pos if decide(r, mc, mm) is None]
    L += [f"Refused positives: {len(refused)}, of which the best match was the right query for {sum(r['best'] == r['truth'] for r in refused)}; "
          f"refused by cosine alone {sum(r['cosine'] < mc and r['margin'] >= mm for r in refused)}, by margin alone {sum(r['cosine'] >= mc and r['margin'] < mm for r in refused)}, by both {sum(r['cosine'] < mc and r['margin'] < mm for r in refused)}."]
    L += ["", "## Negatives, frozen router", "", "| Group | n | refused | answered as |", "|---|---|---|---|"]
    nb = negblock(neg, mc, mm)
    L += [f"| {g} | {n} | {f} | {'; '.join(ans) if ans else '--'} |" for g, n, f, ans in nb]
    L += ["", "## Best match without refusal (argmax), by register: how often the closest query is the right one", "", "| Register | n | argmax right |", "|---|---|---|"]
    for k in REG + ["all"]:
        sub = [r for r in pos if k == "all" or r["register"] == k]
        L.append(f"| {k} | {len(sub)} | {sum(r['best'] == r['truth'] for r in sub)} |")
    L += ["", "## Post-hoc threshold sensitivity (NOT the reported result; thresholds were frozen on the development set)", "",
          "| min cosine | min margin | right | refused | misrouted | negatives refused | nDCG@10 routed |", "|---|---|---|---|---|---|---|"]
    for mc2 in (0.40, 0.35, 0.30, 0.25, 0.20):
        for mm2 in (0.02, 0.01):
            b = block(pos, mc2, mm2, "register", [])[0]; nr = negblock(neg, mc2, mm2)[-1][2]
            L.append(f"| {mc2:.2f} | {mm2:.2f} | {b[2]} | {b[3]} | {b[4]} | {nr}/{len(neg)} | {b[6]:.3f} |")
    L += ["", "## Every paraphrase", "", "| Writer | Query | Register | Decision | Best | Cosine | Margin | Text |", "|---|---|---|---|---|---|---|---|"]
    for r in pos:
        d = decide(r, mc, mm)
        L.append(f"| {r['writer']} | {r['truth']} | {r['register']} | {'right' if d == r['truth'] else 'refused' if d is None else 'WRONG ' + d} | {r['best']} | {r['cosine']:.2f} | {r['margin']:.3f} | {r['text'][:90]} |")
    L += ["", "## Every negative", "", "| Writer | Group | Decision | Best | Cosine | Margin | Text |", "|---|---|---|---|---|---|---|"]
    for r in neg:
        d = decide(r, mc, mm)
        L.append(f"| {r['writer']} | {r['group']} | {'refused' if d is None else 'ANSWERED ' + d} | {r['best']} | {r['cosine']:.2f} | {r['margin']:.3f} | {r['text'][:90]} |")
    out = os.path.join(ROOT, "results", "derived", "eval", "query_routing_summary.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    # paper table
    T = ["\\begin{tabular}{@{}lrrrrrr@{}}", "\\toprule",
         "Query wording & $n$ & right & refused & wrong & nDCG@10 routed & oracle \\\\", "\\midrule"]
    lab = {"formal": "Policy wording", "analyst": "Analyst shorthand", "example": "Description of a meme", "all": "All paraphrases"}
    for k, n, r, f, w, p, nd, od in by_reg:
        T.append(f"{lab[k]} & {n} & {r} & {f} & {w} & {nd:.3f} & {od:.3f} \\\\")
    T.append("\\midrule")
    for g, n, f, ans in nb:
        T.append(f"Negatives: {g.replace('_', ' ')} & {n} & -- & {f} & {n - f} & -- & -- \\\\")
    T += ["\\bottomrule", "\\end{tabular}"]
    open(os.path.join(ROOT, "paper", "tables", "routing.tex"), "w", encoding="utf-8").write("\n".join(T) + "\n")
    print("\n".join(L[:40])); print(f"[routing] -> {out}, paper/tables/routing.tex")


if __name__ == "__main__":
    main()

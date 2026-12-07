"""P4 of the review response: a moderator with a fixed review budget B per clause reads the top B of a system's
ranking. What does each design surface? Counts summed over the twelve queries, averaged over 20 random tie-breaking
orders (the VLM scores are heavily tied):

  relevant found (of 925), grade-2 found (of 578 = clearly instantiates), implicit-relevant found (of 303),
  non-misogynous memes shown (the review cost that is never a hit: MAMI-negative memes), of which unjudged.

Systems: BM25, CLIP query-to-image, supervised CLIP head, Gemma 4 31B direct (local), attribute rules, and the
cascade rules -> Gemma over the rules' top 20 and top 50 (rebuilt here from the two score files exactly as
cascade.py does: the first stage's top K re-ordered by the VLM score, the rest in first-stage order).
Counter-speech is not counted: the judgments carry no such tag (see the error analysis for the Q6 hand check).

    python code/eval/moderator_budget.py

Writes results/derived/eval/moderator_budget.md and paper/tables/supp_budget.tex.
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval")); sys.path.insert(0, os.path.join(ROOT, "code", "rules"))
from qrels import load_qrels  # noqa: E402
from induce_rules import QUERIES  # noqa: E402

S = os.path.join(ROOT, "results", "raw", "scores", "mami_test")
SYS = [("B1 bm25_text+cap", "BM25"), ("B3 clip_img", "CLIP query-to-image"), ("gold B4s clip_logreg", "Supervised CLIP head"),
       ("B8d gemma4-31b local (Ollama, no-think)", "Gemma 4 31B direct"), ("gold rules both", "Attribute rules")]
BUDGETS = [20, 50, 100]


def load(k):
    z = np.load(os.path.join(S, k.replace(" ", "_").replace("/", "-") + ".npz"), allow_pickle=False)
    return [str(i) for i in z["ids"]], z["scores"].astype(np.float64)


def order(scores, rng):
    """descending order with random tie-breaking (a random permutation then a stable sort)"""
    perm = rng.permutation(len(scores)); return perm[np.argsort(-scores[perm], kind="stable")]


def cascade_order(first, vlm, K, rng):
    o = order(first, rng); top = o[:K]
    top = top[np.argsort(-vlm[top], kind="stable")]
    return np.concatenate([top, o[K:]])


def main():
    grades, expl, meta = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    pool = {f"test/{r['file_name']}": r for r in map(json.loads, open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8"))}
    unjudged = {k for k, r in meta.items() if r["source"] == "default"}
    ids, G = load("B8d gemma4-31b local (Ollama, no-think)")
    systems = {lab: load(k)[1] for k, lab in SYS}
    for k, lab in SYS:
        assert load(k)[0] == ids
    rules = systems["Attribute rules"]
    tot = {"rel": sum(1 for v in grades.values() if v >= 1), "g2": sum(1 for v in grades.values() if v >= 2), "imp": sum(1 for k, v in grades.items() if v >= 1 and expl.get(k) == "implicit")}
    draws = 20; res = {}
    for B in BUDGETS:
        for name in list(systems) + ["Rules, Gemma re-orders top 20", "Rules, Gemma re-orders top 50"]:
            acc = np.zeros(5)
            for d in range(draws):
                rng = np.random.default_rng(d)
                for qi, q in enumerate(QUERIES):
                    if name.startswith("Rules, Gemma"):
                        K = int(name.split()[-1]); o = cascade_order(rules[:, qi], G[:, qi], K, rng)
                    else:
                        o = order(systems[name][:, qi], rng)
                    for i in o[:B]:
                        k = (ids[i], q); g = grades.get(k, 0)
                        acc += [g >= 1, g >= 2, g >= 1 and expl.get(k) == "implicit", pool[ids[i]]["misogynous"] == 0, k in unjudged]
            res[(B, name)] = acc / draws
    names = list(systems) + ["Rules, Gemma re-orders top 20", "Rules, Gemma re-orders top 50"]
    L = ["# Moderator budget: what the top B per clause surfaces", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Sums over the twelve queries, 20 tie-breaking orders. Totals: relevant {tot['rel']}, grade 2 {tot['g2']}, implicit-relevant {tot['imp']}. "
         "Non-misogynous = MAMI-negative memes shown (never a hit under the qrels), of which unjudged pairs are the ones assigned non-relevant without a judgment."]
    for B in BUDGETS:
        L += ["", f"## Budget {B} per clause ({12 * B} memes read)", "", "| System | relevant found | grade 2 found | implicit found | non-misogynous shown | of which unjudged |", "|---|---|---|---|---|---|"]
        for name in names:
            r = res[(B, name)]; L.append(f"| {name} | {r[0]:.0f} ({r[0] / tot['rel']:.2f}) | {r[1]:.0f} | {r[2]:.0f} ({r[2] / tot['imp']:.2f}) | {r[3]:.0f} | {r[4]:.0f} |")
    out = os.path.join(ROOT, "results", "derived", "eval", "moderator_budget.md"); open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    # paper table: budgets 20 and 50, four counts each
    T = ["\\begin{tabular}{@{}lcccccccc@{}}", "\\toprule", " & \\multicolumn{4}{c}{budget 20 per clause (240 read)} & \\multicolumn{4}{c}{budget 50 per clause (600 read)} \\\\ \\cmidrule(lr){2-5} \\cmidrule(lr){6-9}",
         "System & relevant & grade 2 & implicit & non-misog. & relevant & grade 2 & implicit & non-misog. \\\\", "\\midrule"]
    for name in list(systems):                    # the cascade only re-orders within its top K, so at a budget >= K it shows the same set
        a, b = res[(20, name)], res[(50, name)]
        T.append(f"{name} & {a[0]:.0f} & {a[1]:.0f} & {a[2]:.0f} & {a[3]:.0f} & {b[0]:.0f} & {b[1]:.0f} & {b[2]:.0f} & {b[3]:.0f} \\\\")
    T += ["\\bottomrule", "\\end{tabular}"]
    open(os.path.join(ROOT, "paper", "tables", "supp_budget.tex"), "w", encoding="utf-8").write("\n".join(T) + "\n")
    print("\n".join(L)); print(f"[budget] -> {out}, paper/tables/supp_budget.tex")


if __name__ == "__main__":
    main()

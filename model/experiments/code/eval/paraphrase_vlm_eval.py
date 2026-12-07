"""D-028 VLM counterpart: the direct Gemma ranking with the twelve definitions replaced by a writer's
analyst-register paraphrases, over the 472-meme pool. Compared on the pool with the original-definition run
restricted to the same memes: macro and per-query nDCG@10 (pool memes only, human qrels, twenty tie orders),
Kendall tau and top-10 overlap with the original ranking on the pool. Next to it: the rules under the frozen
router for the same analyst paraphrases (routing accuracy from query_routing_summary.md).

    python code/eval/paraphrase_vlm_eval.py

Writes results/derived/eval/paraphrase_vlm.md.
"""
import json
import os
import sys
import time

import numpy as np
from scipy.stats import kendalltau

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval")); sys.path.insert(0, os.path.join(ROOT, "code", "rules"))
from qrels import load_qrels  # noqa: E402
import induce_rules  # noqa: E402
from induce_rules import QUERIES  # noqa: E402

RAW = os.path.join(ROOT, "results", "raw")


def load(fn, ids):
    gl = {}
    for l in open(os.path.join(RAW, fn), encoding="utf-8"):
        r = json.loads(l)
        if r["status"] == "ok":
            gl[r["id"]] = r["scores"]
    miss = [i for i in ids if i not in gl]
    return np.array([[gl[i][q] if i in gl else 0 for q in QUERIES] for i in ids], np.float32), miss


def ndcg(S, ids, grades, expl, draws=20):
    rng = np.random.default_rng(0); per = []
    for qi, q in enumerate(QUERIES):
        g = np.array([grades.get((i, q), 0) for i in ids]); imp = np.array([expl.get((i, q)) == "implicit" for i in ids]); v = []
        for _ in range(draws):
            perm = rng.permutation(len(ids)); v.append(induce_rules.M.all_metrics(g[perm], S[perm, qi], imp[perm])["ndcg@10"])
        per.append(float(np.mean(v)))
    return float(np.mean(per)), per


def main():
    pool = [l.strip() for l in open(os.path.join(ROOT, "benchmark", "paraphrase_pool", "pool_ids.txt"), encoding="utf-8") if l.strip()]
    grades, expl, _ = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    runs = {"original definitions": "vlm_gemma4_31b_test.jsonl", "W1 analyst": "vlm_gemma4_31b_test_defs_KK_analyst.jsonl", "W2 analyst": "vlm_gemma4_31b_test_defs_SS_analyst.jsonl"}
    S = {}
    for k, fn in runs.items():
        S[k], miss = load(fn, pool); assert not miss, (k, len(miss))
    rel_in_pool = sum(1 for (i, q), g in grades.items() if g >= 1 and i in set(pool))
    L = [f"# Direct VLM ranking under paraphrased definitions (pool of {len(pool)} memes, {rel_in_pool} relevant pairs)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Gemma 4 31B local, think off, original prompt wording; the twelve definitions replaced by each writer's analyst-register "
         "paraphrases (benchmark/paraphrase_pool/definitions_*_analyst.json). Everything scored on the pool only; the original run restricted to the pool. Twenty tie orders.", "",
         "| Run | nDCG@10 (pool) | Kendall tau to original | top-10 overlap | per query nDCG@10 |", "|---|---|---|---|---|"]
    base, per0 = ndcg(S["original definitions"], pool, grades, expl)
    for k in runs:
        m, per = ndcg(S[k], pool, grades, expl)
        taus, ov = [], []
        for qi in range(12):
            a, b = S["original definitions"][:, qi], S[k][:, qi]
            taus.append(kendalltau(a, b).correlation)
            ta, tb = set(np.argsort(-a, kind="stable")[:10]), set(np.argsort(-b, kind="stable")[:10]); ov.append(len(ta & tb) / 10)
        L.append(f"| {k} | {m:.3f} | {np.nanmean(taus):.2f} | {np.mean(ov):.2f} | " + " ".join(f"{x:.2f}" for x in per) + " |")
    # rules for the same paraphrases: routing accuracy of the analyst register (from the frozen-router evaluation)
    L += ["", "Rules under the frozen router for the same analyst paraphrases: 16/24 routed right, 7 refused, 1 wrong "
          "(results/derived/eval/query_routing_summary.md); a routed clause returns the clause's own ranking, unchanged by the wording."]
    out = os.path.join(ROOT, "results", "derived", "eval", "paraphrase_vlm.md"); open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"[paraphrase-vlm] -> {out}")


if __name__ == "__main__":
    main()

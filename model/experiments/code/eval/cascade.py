"""Two-stage cascades on the human qrels: a cheap first stage, the VLM reranks its top K.

    python code/eval/cascade.py --qrels benchmark/qrels/qrels_v1.jsonl --tag v1

For each first stage (CLIP image, BM25, and every system passed with --extra) and each K, the first stage's
top-K documents are re-ordered by the VLM's score (ties by the first-stage score) and the
rest keep their first-stage order. Cost = K VLM calls per query instead of the whole
collection. Reported: nDCG@10, AP, implicit R@20 per (first stage, K), with the VLM alone
and the first stage alone as the two ends of the curve; VLM = B8c (Gemma 4 31B, API) and
B8 (Qwen3-VL 8B). No inference is run: every score already exists. Because K is swept on
the test qrels, the whole curve is reported and no single K is claimed.
Writes results/derived/eval/<tag>/cascade.md.
"""
import argparse
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from run_eval import load_scores, evaluate_all  # noqa: E402
from qrels import load_qrels, QUERIES  # noqa: E402

FIRST = ["B3 clip_img", "B1 bm25_text+cap"]
KS = [10, 20, 50, 100, 200]


def cascade(first, vlm, K):
    ids, S1 = first; _, S2 = vlm
    out = np.zeros_like(S1)
    for qi in range(S1.shape[1]):
        order = np.argsort(-S1[:, qi], kind="stable")
        top, rest = order[:K], order[K:]
        top = top[np.lexsort((-S1[top, qi], -S2[top, qi]))]          # VLM score first, first-stage score breaks ties
        ranked = np.concatenate([top, rest])
        out[ranked, qi] = np.arange(len(ranked), 0, -1)               # rank-derived score
    return ids, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qrels", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--extra", nargs="*", default=[], help="extra first stages as name=path/to.npz (ids, scores)")
    a = ap.parse_args()
    rng = np.random.default_rng(0); t0 = time.time()
    systems, _ = load_scores("mami_test")
    first = list(FIRST)
    for e in a.extra:
        name, path = e.split("=", 1)
        z = np.load(path, allow_pickle=False); systems[name] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64)); first.insert(0, name)
    grades, expl, _ = load_qrels(a.qrels)
    doc_ids = list(systems["B1 bm25_text+cap"][0])
    vlms = {"B8c gemma-4-31b 0-100 (API)": "Gemma 4 31B", "B8 vlm_qwen3-vl-8b": "Qwen3-VL 8B"}
    cands = {}
    for vk, vname in vlms.items():
        cands[f"{vname} alone"] = systems[vk]
        for f in first:
            cands[f"{f} alone"] = systems[f]
            for K in KS:
                cands[f"{f} -> {vname} top-{K}"] = cascade(systems[f], systems[vk], K)
    res, _ = evaluate_all(cands, grades, expl, doc_ids, rng, 5)
    m = lambda n, k: float(np.nanmean([res[n][q][k] for q in QUERIES]))
    out = os.path.join(ROOT, "results", "derived", "eval", a.tag); os.makedirs(out, exist_ok=True)
    L = [f"# Two-stage cascades ({a.tag})", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}. First stage ranks the collection; the VLM re-orders the first stage's top K; "
         "K is swept on the test qrels, so the curve is reported and no K is chosen. Cost column = VLM calls per query (36 s each locally for Gemma 4 31B with thinking off).", ""]
    for vk, vname in vlms.items():
        L += [f"## Reranker: {vname} (alone: nDCG@10 {m(f'{vname} alone', 'ndcg@10'):.3f}, AP {m(f'{vname} alone', 'ap'):.3f}, implicit R@20 {m(f'{vname} alone', 'implicit_r@20'):.3f}; 1,000 calls per query)", "",
              "| First stage | alone | " + " | ".join(f"top-{K}" for K in KS) + " |", "|---|---|" + "---|" * len(KS)]
        for f in first:
            L.append(f"| {f} | {m(f'{f} alone', 'ndcg@10'):.3f} | " + " | ".join(f"{m(f'{f} -> {vname} top-{K}', 'ndcg@10'):.3f}" for K in KS) + " |")
        L += ["", "AP:", "", "| First stage | alone | " + " | ".join(f"top-{K}" for K in KS) + " |", "|---|---|" + "---|" * len(KS)]
        for f in first:
            L.append(f"| {f} | {m(f'{f} alone', 'ap'):.3f} | " + " | ".join(f"{m(f'{f} -> {vname} top-{K}', 'ap'):.3f}" for K in KS) + " |")
        L += ["", "Implicit R@20:", "", "| First stage | alone | " + " | ".join(f"top-{K}" for K in KS) + " |", "|---|---|" + "---|" * len(KS)]
        for f in first:
            L.append(f"| {f} | {m(f'{f} alone', 'implicit_r@20'):.3f} | " + " | ".join(f"{m(f'{f} -> {vname} top-{K}', 'implicit_r@20'):.3f}" for K in KS) + " |")
        L.append("")
    open(os.path.join(out, "cascade.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    import json
    json.dump({n: {k: m(n, k) for k in ("ndcg@10", "ap", "implicit_r@20")} for n in cands}, open(os.path.join(out, "cascade.json"), "w", encoding="utf-8"), indent=1)
    print("\n".join(L)); print(f"[cascade] -> {out}/cascade.md ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

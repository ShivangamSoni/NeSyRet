"""Prompt sensitivity of the direct VLM ranking (B8d, Gemma 4 31B local, think off): the same twelve query
definitions under three prompt wordings (original, p1, p2; code/baselines/vlm_rerank.py PROMPT_VARIANTS).

    python code/eval/prompt_sensitivity_vlm.py

Writes results/raw/scores/mami_test/B8d_gemma4-31b_local_p{1,2}.npz (same layout as the B8d file) so that
run_eval.py can score them as extra systems, and results/derived/eval/prompt_sensitivity_vlm.md with the
rank agreement between wordings: per query, Kendall tau over all 1,000 memes, Spearman, top-10 and top-50
overlap, and the share of memes whose score changes. The nDCG numbers come from run_eval (tie-averaged).
"""
import json
import os
import sys
import time

import numpy as np
from scipy.stats import kendalltau, spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "rules"))
from induce_rules import QUERIES  # noqa: E402

RAW = os.path.join(ROOT, "results", "raw")
SC = os.path.join(ROOT, "results", "raw", "scores", "mami_test")
FILES = {"original": "vlm_gemma4_31b_test.jsonl", "p1": "vlm_gemma4_31b_test_p1.jsonl", "p2": "vlm_gemma4_31b_test_p2.jsonl"}


def load(fn, ids):
    gl = {}
    for l in open(os.path.join(RAW, fn), encoding="utf-8"):
        r = json.loads(l)
        if r["status"] == "ok":
            gl[r["id"]] = r["scores"]
    return np.array([[gl[i][q] if i in gl else 0 for q in QUERIES] for i in ids], np.float32), len(gl)


def main():
    ids = [f"test/{json.loads(l)['file_name']}" for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8") if l.strip()]
    S, n = {}, {}
    for k, fn in FILES.items():
        S[k], n[k] = load(fn, ids)
    for k in ("p1", "p2"):
        np.savez(os.path.join(SC, f"B8d_gemma4-31b_local_{k}.npz"), ids=np.array(ids), scores=S[k])
    L = [f"# Prompt sensitivity of the direct VLM ranking (Gemma 4 31B local, think off)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Memes scored: " + ", ".join(f"{k} {n[k]}/1000" for k in FILES) + ". "
         "Three wordings of the scoring prompt around the same twelve definitions (`vlm_rerank.py PROMPT_VARIANTS`, written before any variant ran). "
         "nDCG on the human qrels is reported by run_eval (tie-averaged) as the extra systems `B8d p1` and `B8d p2`.", "",
         "## Rank agreement with the original wording, per query (1,000 memes)", "",
         "| Query | pair | Kendall tau | Spearman | top-10 overlap | top-50 overlap | memes with a changed score | mean abs. change (0-100) |", "|---|---|---|---|---|---|---|---|"]
    agg = {p: {"tau": [], "rho": [], "t10": [], "t50": [], "chg": [], "abs": []} for p in ("p1", "p2", "p1-p2")}
    for qi, q in enumerate(QUERIES):
        for p, (A, B) in (("p1", (S["original"], S["p1"])), ("p2", (S["original"], S["p2"])), ("p1-p2", (S["p1"], S["p2"]))):
            a, b = A[:, qi], B[:, qi]
            tau = kendalltau(a, b).correlation; rho = spearmanr(a, b).correlation
            ta, tb = set(np.argsort(-a, kind="stable")[:10]), set(np.argsort(-b, kind="stable")[:10])
            fa, fb = set(np.argsort(-a, kind="stable")[:50]), set(np.argsort(-b, kind="stable")[:50])
            chg = float(np.mean(a != b)); ab = float(np.mean(np.abs(a - b)))
            for kk, v in (("tau", tau), ("rho", rho), ("t10", len(ta & tb) / 10), ("t50", len(fa & fb) / 50), ("chg", chg), ("abs", ab)):
                agg[p][kk].append(v)
            L.append(f"| {q} | {p} | {tau:.2f} | {rho:.2f} | {len(ta & tb)}/10 | {len(fa & fb)}/50 | {chg:.2f} | {ab:.1f} |")
    L += ["", "## Mean over queries", "", "| pair | Kendall tau | Spearman | top-10 overlap | top-50 overlap | changed score | mean abs. change |", "|---|---|---|---|---|---|---|"]
    for p in agg:
        m = {k: float(np.nanmean(v)) for k, v in agg[p].items()}
        L.append(f"| {p} | {m['tau']:.2f} | {m['rho']:.2f} | {m['t10']:.2f} | {m['t50']:.2f} | {m['chg']:.2f} | {m['abs']:.1f} |")
    out = os.path.join(ROOT, "results", "derived", "eval", "prompt_sensitivity_vlm.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[-6:])); print(f"[prompt-sensitivity] -> {out}; npz for p1, p2 in {SC}")


if __name__ == "__main__":
    main()

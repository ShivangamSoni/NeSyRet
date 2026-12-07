"""Figures for the paper, generated from the result files.

    python code/paper/make_figures.py

per_query.pdf      nDCG@10 per query for four systems (attribute rules, VLM direct, supervised CLIP, CLIP-predicate rules)
implicit.pdf       implicit-only vs explicit-only nDCG@10 per system (scatter)
cascade.pdf        nDCG@10 against VLM calls per query for the cascades
Writes paper/figures/*.pdf.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EV = os.path.join(ROOT, "results", "derived", "eval")
OUT = os.path.join(ROOT, "paper", "figures")
Q = [f"Q{i}" for i in range(1, 13)]
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})


def main():
    os.makedirs(OUT, exist_ok=True)
    d = json.load(open(os.path.join(EV, "v1", "metrics.json"), encoding="utf-8"))["per_query"]
    systems = [("gold rules both", "Rules over VLM attributes + CLIP predicates"), ("B8c gemma-4-31b 0-100 (API)", "Gemma 4 31B, direct"),
               ("gold B4s clip_logreg", "Supervised CLIP head"), ("gold rules clip", "Rules over CLIP predicates")]
    # per query bars
    fig, ax = plt.subplots(figsize=(5.2, 2.1))
    w = 0.2; x = np.arange(12)
    for i, (k, lab) in enumerate(systems):
        ax.bar(x + (i - 1.5) * w, [d[k][q]["ndcg@10"] for q in Q], w, label=lab)
    ax.set_xticks(x); ax.set_xticklabels(Q); ax.set_ylabel("nDCG@10"); ax.set_ylim(0, 1.02)
    ax.legend(ncol=2, fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.22))
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "per_query.pdf")); plt.close(fig)
    # implicit vs explicit scatter
    fig, ax = plt.subplots(figsize=(3.0, 2.6))
    pts = [("gold rules both", "Attr. rules"), ("B8c gemma-4-31b 0-100 (API)", "Gemma 31B"),
           ("gold B4s clip_logreg", "CLIP head"), ("gold M2f concept_logreg", "Concept head"), ("gold rules clip", "CLIP rules"), ("B8 vlm_qwen3-vl-8b", "Qwen 8B"),
           ("B7 category", "Category"), ("B3 clip_img", "CLIP img"), ("B1 bm25_text+cap", "BM25"), ("B2 dense_text+cap", "Dense")]
    for k, lab in pts:
        if k in d:
            xe = np.nanmean([d[k][q]["ndcg@10_explicit_only"] for q in Q]); yi = np.nanmean([d[k][q]["ndcg@10_implicit_only"] for q in Q])
            ax.scatter(xe, yi, s=14, color="#7e57c2" if "rules" in k else "#555"); ax.annotate(lab, (xe, yi), fontsize=6, xytext=(3, 2), textcoords="offset points")
    ax.set_xlabel("nDCG@10, explicit-only qrels"); ax.set_ylabel("nDCG@10, implicit-only qrels")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "implicit.pdf")); plt.close(fig)
    # cascade curve
    c = json.load(open(os.path.join(EV, "v1", "cascade.json"), encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(3.2, 2.4))
    for k, lab in [("gold rules both", "Attribute rules"), ("gold rules clip", "CLIP-predicate rules"), ("gold B4s clip_logreg", "Supervised CLIP head"), ("B1 bm25_text+cap", "BM25")]:
        xs = [0, 10, 20, 50, 100, 200]; ys = [c[f"{k} alone"]["ndcg@10"]] + [c[f"{k} -> Gemma 4 31B top-{K}"]["ndcg@10"] for K in xs[1:]]
        ax.plot(xs, ys, marker="o", ms=3, label=lab)
    ax.axhline(c["Gemma 4 31B alone"]["ndcg@10"], ls="--", color="#999", lw=0.8); ax.text(205, c["Gemma 4 31B alone"]["ndcg@10"] + 0.01, "VLM alone\n(1,000 calls)", fontsize=6, ha="right")
    ax.set_xlabel("VLM calls per query (top-$K$ re-ordered)"); ax.set_ylabel("nDCG@10"); ax.set_xscale("symlog", linthresh=10); ax.legend(fontsize=6, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "cascade.pdf")); plt.close(fig)
    print(f"[figures] -> {OUT}")


if __name__ == "__main__":
    main()

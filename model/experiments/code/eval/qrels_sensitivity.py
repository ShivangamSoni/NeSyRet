"""P1 of the review response (14 Sep): the 5,604 non-misogynous pairs that were never judged are assigned
non-relevant. Three things about that assumption:

  --exposure   how many top-10 / top-50 slots of every main-table system are unjudged pairs (from the score files)
  --bound      nDCG@10 under the worst case for each system: every unjudged pair in its own top 10 counted relevant
               (grade 1), the other systems unchanged; and the "all unjudged relevant" ceiling for reference
  --plan       freeze the sensitivity judging sample: 500 unjudged pairs drawn uniformly (seed 20260914) plus every
               unjudged pair that any main-table system ranks in its top 20, split between J1 and J2 by query,
               written to benchmark/assignments/sensitivity.jsonl (block "sensitivity", blind)
  --scenario   after judging: rebuild the qrels with the sensitivity judgments added and re-score every system
               (reads benchmark/judgments/*.jsonl rows with block == "sensitivity")

    python code/eval/qrels_sensitivity.py --exposure --bound --plan
    python code/eval/qrels_sensitivity.py --scenario

Writes results/derived/eval/qrels_sensitivity.md and paper/tables/supp_sensitivity.tex.
"""
import argparse
import json
import os
import random
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval")); sys.path.insert(0, os.path.join(ROOT, "code", "rules"))
from qrels import load_qrels  # noqa: E402
import induce_rules  # noqa: E402
from induce_rules import QUERIES  # noqa: E402

S = os.path.join(ROOT, "results", "raw", "scores", "mami_test")
MAIN = [("B1 bm25_text+cap", "BM25"), ("B2 dense_text+cap", "Dense text"), ("B3 clip_img", "CLIP query-to-image"),
        ("B7 category", "Category retriever"), ("gold B4s clip_logreg", "Supervised CLIP head"), ("gold M2f concept_logreg", "Concept head"),
        ("B8 vlm_qwen3-vl-8b", "Qwen3-VL 8B"), ("B8c gemma-4-31b 0-100 (API)", "Gemma 4 31B (API)"), ("B8d gemma4-31b local (Ollama, no-think)", "Gemma 4 31B (local)"),
        ("gold rules clip", "Rules, CLIP predicates"), ("gold rules both", "Rules, attributes + CLIP")]


def fname(k):
    return os.path.join(S, k.replace(" ", "_").replace("/", "-") + ".npz")


def load_scores():
    out = {}
    for k, lab in MAIN:
        z = np.load(fname(k), allow_pickle=False); out[k] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64))
    return out


def ndcg_all(scores, ids, grades, expl, draws=20, seed=0):
    """Macro nDCG@10 averaged over random tie-breaking orders, as run_eval does (the VLM scores are heavily tied)."""
    rng = np.random.default_rng(seed); per = []
    for qi, q in enumerate(QUERIES):
        g = np.array([grades.get((i, q), 0) for i in ids]); imp = np.array([expl.get((i, q)) == "implicit" for i in ids])
        vals = []
        for _ in range(draws):
            perm = rng.permutation(len(ids))
            vals.append(induce_rules.M.all_metrics(g[perm], scores[perm, qi], imp[perm])["ndcg@10"])
        per.append(float(np.mean(vals)))
    return float(np.mean(per)), per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exposure", action="store_true"); ap.add_argument("--bound", action="store_true")
    ap.add_argument("--plan", action="store_true"); ap.add_argument("--scenario", action="store_true")
    ap.add_argument("--n-uniform", type=int, default=500); ap.add_argument("--seed", type=int, default=20260914)
    a = ap.parse_args()
    grades, expl, meta = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    unjudged = {k for k, r in meta.items() if r["source"] == "default"}
    print(f"[sens] unjudged pairs {len(unjudged)} over {len({k[0] for k in unjudged})} memes")
    sc = load_scores()
    L = [f"# Sensitivity of the results to the unjudged pairs", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}. qrels v1: {len(meta)} pairs, "
         f"{len(meta) - len(unjudged)} judged directly, {len(unjudged)} non-misogynous pairs assigned non-relevant."]
    rows = []
    if a.exposure or a.bound:
        L += ["", "## Exposure: unjudged pairs among each system's top slots, and the worst-case bound", "",
              "| System | nDCG@10 | unjudged in top 10 (of 120) | in top 20 (of 240) | in top 50 (of 600) | nDCG@10 if every unjudged pair in its top 10 were relevant |", "|---|---|---|---|---|---|"]
        for k, lab in MAIN:
            ids, X = sc[k]; base, _ = ndcg_all(X, ids, grades, expl)
            cnt = {10: 0, 20: 0, 50: 0}; own = {}
            for qi, q in enumerate(QUERIES):
                order = np.argsort(-X[:, qi], kind="stable")
                for K in cnt:
                    cnt[K] += sum((ids[i], q) in unjudged for i in order[:K])
                for i in order[:10]:
                    if (ids[i], q) in unjudged:
                        own[(ids[i], q)] = 1
            g2 = dict(grades); g2.update(own); worst, _ = ndcg_all(X, ids, g2, expl)
            rows.append((lab, base, cnt[10], cnt[20], cnt[50], worst))
            L.append(f"| {lab} | {base:.3f} | {cnt[10]} | {cnt[20]} | {cnt[50]} | {worst:.3f} |")
        T = ["\\begin{tabular}{@{}lccccc@{}}", "\\toprule", "System & nDCG@10 & \\multicolumn{3}{c}{unjudged pairs among the top} & if all its unjudged \\\\",
             " & & 10 & 20 & 50 & top-10 pairs were relevant \\\\", "\\midrule"]
        T += [f"{lab} & {b:.3f} & {c10}/120 & {c20}/240 & {c50}/600 & {w:.3f} \\\\" for lab, b, c10, c20, c50, w in rows]
        T += ["\\bottomrule", "\\end{tabular}"]
        os.makedirs(os.path.join(ROOT, "paper", "tables"), exist_ok=True)
        open(os.path.join(ROOT, "paper", "tables", "supp_sensitivity.tex"), "w", encoding="utf-8").write("\n".join(T) + "\n")
    if a.plan:
        top20 = set()
        for k, lab in MAIN:
            ids, X = sc[k]
            for qi, q in enumerate(QUERIES):
                for i in np.argsort(-X[:, qi], kind="stable")[:20]:
                    if (ids[i], q) in unjudged:
                        top20.add((ids[i], q))
        rng = random.Random(a.seed); pool = sorted(unjudged - top20); uni = set(rng.sample(pool, a.n_uniform))
        sample = sorted(top20 | uni, key=lambda t: (int(t[1][1:]), t[0]))
        plan = []
        for n, (i, q) in enumerate(sample):
            judge = "J1" if int(q[1:]) % 2 == 1 else "J2"       # odd queries to J1, even to J2, as the other blocks
            plan.append({"judge": judge, "query": q, "file_name": i.split("/", 1)[1], "mode": "blind", "order": n, "block": "sensitivity",
                         "why": "top20" if (i, q) in top20 else "uniform"})
        p = os.path.join(ROOT, "benchmark", "assignments", "sensitivity.jsonl")
        with open(p, "w", encoding="utf-8") as fh:
            for r in plan:
                fh.write(json.dumps(r) + "\n")
        L += ["", f"## Sensitivity judging plan: `benchmark/assignments/sensitivity.jsonl`", "",
              f"{len(plan)} pairs = {len(top20)} unjudged pairs that some main-table system ranks in its top 20 + {a.n_uniform} drawn uniformly (seed {a.seed}) from the rest; "
              f"J1 {sum(r['judge'] == 'J1' for r in plan)}, J2 {sum(r['judge'] == 'J2' for r in plan)}; blind, same guideline. Frozen before any judging."]
        print(L[-1])
    if a.scenario:
        # the judgment rows carry no block field; a planned pair was never judged before, so any blind row for it is this block's
        plan = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "assignments", "sensitivity.jsonl"), encoding="utf-8")]
        planned = {(f"test/{p['file_name']}", p["query"]) for p in plan}
        latest = {}
        jd = os.path.join(ROOT, "benchmark", "judgments")
        merged = os.path.join(ROOT, "benchmark", "qrels", "qrels_sensitivity.jsonl")
        if os.path.isdir(jd) and any(f.endswith(".jsonl") for f in os.listdir(jd)):
            for fn in sorted(os.listdir(jd)):
                if fn.endswith(".jsonl"):
                    for l in open(os.path.join(jd, fn), encoding="utf-8"):
                        if l.strip():
                            r = json.loads(l)
                            k = (f"test/{r['file_name']}", r["query"])
                            if k in planned and r.get("mode") == "blind":
                                latest[k] = (int(r["grade"]), r.get("explicitness"))
        else:  # the released form: one merged row per judged pair
            for l in open(merged, encoding="utf-8"):
                if l.strip():
                    r = json.loads(l); latest[(f"test/{r['file_name']}", r["query"])] = (int(r["grade"]), r.get("explicitness"))
        done = [p for p in plan if (f"test/{p['file_name']}", p["query"]) in latest]
        rel = [p for p in done if latest[(f"test/{p['file_name']}", p["query"])][0] >= 1]
        uni_done = [p for p in done if p["why"] == "uniform"]; uni_rel = [p for p in rel if p["why"] == "uniform"]
        L += ["", "## Scenario: qrels v1 plus the sensitivity judgments", "",
              f"Judged {len(done)}/{len(plan)} planned pairs; relevant {len(rel)}. Uniform sample: {len(uni_rel)}/{len(uni_done)} relevant "
              f"(prevalence {len(uni_rel) / max(1, len(uni_done)):.3f}; expected relevant among all {len(unjudged)} unjudged pairs about {len(uni_rel) / max(1, len(uni_done)) * len(unjudged):.0f}). "
              f"Top-20 pairs: {sum(p['why'] == 'top20' for p in rel)}/{sum(p['why'] == 'top20' for p in done)} relevant.", "",
              "| System | nDCG@10, qrels v1 | with the sensitivity judgments | change |", "|---|---|---|---|"]
        g2 = dict(grades); e2 = dict(expl)
        for k, (g, e) in latest.items():
            g2[k] = g; e2[k] = e if g >= 1 else None
        for k, lab in MAIN:
            ids, X = sc[k]; b, _ = ndcg_all(X, ids, grades, expl); s2, _ = ndcg_all(X, ids, g2, e2)
            L.append(f"| {lab} | {b:.3f} | {s2:.3f} | {s2 - b:+.3f} |")
    out = os.path.join(ROOT, "results", "derived", "eval", "qrels_sensitivity.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L)); print(f"[sens] -> {out}")


if __name__ == "__main__":
    main()

"""Cross-validation on the judged test memes: rules and heads trained on the human labels of the test collection.

    python code/eval/e7_human_induction.py --folds 5 --min-support 5 --features both --tag _gold_both

The 1,000 judged test memes are split into folds (stratified on the misogynous label). On each
training part, rules are induced from the human qrels (grade >= 1 positive) with the recipe of
the reported model (its vocabulary; wide DNF 5x4; bounded ranking tuning, three seeds averaged,
no seed selection) and evaluated on the held-out fold; the folds are averaged. Compared on the
same folds: logistic heads over raw CLIP features and over the same predicates. This is a
diagnostic reported next to the ablations; the reported model is trained on the training
judgments, not on test memes. Writes results/derived/eval/E7_human_induction<tag>.md and the
out-of-fold score matrices results/raw/scores/mami_test/cv_<features><tag>_*.npz.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
sys.path.insert(0, os.path.join(ROOT, "code", "model"))
from score_systems import collection_inputs, FEAT, TAG, TAU, QUERIES, ConceptBank, prompt_columns, bank_columns, dnf, logreg_fit_apply, load_blind_prompts  # noqa: E402
from qrels import load_qrels  # noqa: E402
from induce_rules import evaluate  # noqa: E402
from nesy.symbolic import rule_induction as ri  # noqa: E402
from explore import greedy_dnf, tuned_dnf  # noqa: E402
from freeze import WIDTH, STEPS  # noqa: E402

KEYS = ["ndcg@10", "ndcg@20", "ap", "r@50", "implicit_r@20"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--qrels", default=os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    ap.add_argument("--min-support", type=int, default=None, help="override the inducer's minimum clause support (default 15) for the small human-labelled folds")
    ap.add_argument("--tag", default="")
    ap.add_argument("--width", default=None, help="clauses x literals, e.g. 8x4 (default: WIDTH of the recipe)")
    ap.add_argument("--features", choices=["clip", "attr", "both"], default="clip", help="predicate frame: CLIP predicates, VLM attributes, or both")
    a = ap.parse_args()
    if a.min_support:
        ri.MIN_SUPPORT = a.min_support
    width = tuple(int(x) for x in a.width.split("x")) if a.width else WIDTH
    t0 = time.time(); rng = np.random.default_rng(a.seed)
    prompts = load_blind_prompts()
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    ids, txt, cap, V, U, bank_coll, _ = collection_inputs("mami_test", "ocr")
    fb, _ = bank_columns(TAG, bank_coll)
    frame = pd.concat([fb, prompt_columns(bank, U, V, prompts)], axis=1)
    if a.features in ("attr", "both"):
        from frames import attr_frame
        A, cov = attr_frame("mami_test", ids); print(f"[attr] coverage {cov}/{len(ids)}", flush=True)
        frame = A if a.features == "attr" else pd.concat([frame, A], axis=1)
    X = frame.to_numpy(np.float32); Xraw = np.concatenate([V, U], 1)
    grades, expl, _ = load_qrels(a.qrels)
    Y = np.array([[1 if grades.get((i, q), 0) >= 1 else 0 for q in QUERIES] for i in ids])
    pool = {json.loads(l)["file_name"]: json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8")}
    mis = np.array([pool[i.split("/", 1)[1]]["misogynous"] for i in ids])
    fold = np.zeros(len(ids), int)
    for m in (0, 1):
        idx = np.where(mis == m)[0]; rng.shuffle(idx)
        for k in range(a.folds):
            fold[idx[k::a.folds]] = k

    systems = {"rules, human-induced greedy": [], "rules, human-induced tuned (3-seed mean)": [],
               "B4s raw CLIP, human-trained": [], "M2f concept head, human-trained": []}
    per_q = {k: [] for k in systems}
    oof = {k: np.zeros((len(ids), len(QUERIES)), np.float32) for k in systems}      # out-of-fold scores, whole collection
    for k in range(a.folds):
        tr, te = fold != k, fold == k
        te_ids = [i for i, m in zip(ids, te) if m]
        ri.MAX_CLAUSES, ri.MAX_LEN = width
        rules = greedy_dnf(frame, Y, tr)
        ri.MAX_CLAUSES, ri.MAX_LEN = 3, 3
        Xi = X[tr]
        bounds = {c: (float(np.quantile(Xi[:, j], 0.02)), float(np.quantile(Xi[:, j], 0.98))) for j, c in enumerate(frame.columns)}
        tuned_sc = np.mean([tuned_dnf(rules, frame, Y, tr, tau=TAU, steps=STEPS, seed=s, cut_bounds=bounds)[0] for s in range(3)], 0)
        outs = {"rules, human-induced greedy": dnf.soft(rules, frame, QUERIES, TAU),
                "rules, human-induced tuned (3-seed mean)": tuned_sc,
                "B4s raw CLIP, human-trained": logreg_fit_apply(Xraw[tr], Y[tr], Xraw),
                "M2f concept head, human-trained": logreg_fit_apply(X[tr], Y[tr], X, C_=1.0)}
        for name, sc in outs.items():
            oof[name][te] = sc[te]
            r = evaluate(sc[te], grades, expl, te_ids, 0)
            systems[name].append(r["macro"]); per_q[name].append({q: r["per_query"][q]["ndcg@10"] for q in QUERIES})
        json.dump(rules, open(os.path.join(ROOT, "results", "derived", "eval", f"E7_human_rules{a.tag}_fold{k}.json"), "w", encoding="utf-8"), indent=1)
        if a.features != "clip":
            outs["M2f concept head, human-trained"] = logreg_fit_apply(X[tr], Y[tr], X, C_=1.0)   # head over the same (attribute) frame
        print(f"  fold {k}: " + ", ".join(f"{n.split(',')[0]}{'' if i else ''} {m['ndcg@10']:.3f}" for i, (n, m) in enumerate((n, systems[n][-1]) for n in systems)), flush=True)

    L = ["# Cross-validation on the judged test memes: rules and heads trained on human labels of the test collection", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. {a.folds} folds stratified on the MAMI label; each fold trains on the other {len(ids) * (a.folds - 1) // a.folds} human-judged memes "
         f"and evaluates on its own {len(ids) // a.folds}; numbers are fold means. Vocabulary of the reported model, DNF width {width[0]}x{width[1]}, bounded tuning; minimum clause support {ri.MIN_SUPPORT}. "
         "Diagnostic only; the reported model is trained on the training judgments.", "",
         "| System | " + " | ".join(KEYS) + " |", "|---|" + "---|" * len(KEYS)]
    for n, ms in systems.items():
        L.append(f"| {n} | " + " | ".join(f"{np.mean([m[k] for m in ms]):.3f}" for k in KEYS) + " |")
    full = {n: evaluate(oof[n], grades, expl, ids, 0)["macro"] for n in systems}
    L += ["", "## Whole-collection evaluation of the out-of-fold scores (comparable with E1)", "", "| System | " + " | ".join(KEYS) + " |", "|---|" + "---|" * len(KEYS)]
    for n in systems:
        L.append(f"| {n} | " + " | ".join(f"{full[n][k]:.3f}" for k in KEYS) + " |")
    sd = os.path.join(ROOT, "results", "raw", "scores", "mami_test")
    for n in ("rules, human-induced greedy", "rules, human-induced tuned (3-seed mean)", "M2f concept head, human-trained", "B4s raw CLIP, human-trained"):
        np.savez(os.path.join(sd, f"cv_{a.features}{a.tag}_{n.split(',')[0].replace(' ', '_')}_{'tuned' if 'tuned' in n else 'greedy' if 'greedy' in n else 'head'}.npz"), ids=np.array(ids), scores=oof[n])
    L += ["", "Per-query nDCG@10 (fold mean):", "", "| System | " + " | ".join(QUERIES) + " |", "|---|" + "---|" * len(QUERIES)]
    for n, pq in per_q.items():
        L.append(f"| {n} | " + " | ".join(f"{np.mean([p[q] for p in pq]):.2f}" for q in QUERIES) + " |")
    L += ["", "Human-induced rule sets per fold: `results/derived/eval/E7_human_rules_fold<k>.json`."]
    out = os.path.join(ROOT, "results", "derived", "eval", f"E7_human_induction{a.tag}.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"[E7] -> {out} ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

"""B7: supervised category retriever. A classifier per MAMI sub-task B category trained on
the 10,000 MAMI train memes' own category labels, over raw CLIP [image; text]; each
query is scored by its parent category's probability (max over parents for Q4).

    python code/baselines/category_retriever.py          -> scores for the tuning half and the test set

This is the fair supervised baseline that uses the same labels as the concept bank's
mining. It can only distinguish queries at category level, so it is expected to lose
on sub-category queries (Q1, Q2, Q4, Q6, Q7, Q8, Q11 all sit under "stereotype").
Writes results/raw/b7_category_{tuning,test}.npz and the tuning-half evaluation.
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "code", "rules"), os.path.join(ROOT, "code", "eval"), os.path.join(ROOT, "code", "features")):
    sys.path.insert(0, p)
from induce_rules import load_sample, QUERIES  # noqa: E402
import collections_ as C  # noqa: E402

FEAT = os.path.join(ROOT, "features", "clip-large-p14")
PARENTS = {"Q1": ["stereotype"], "Q2": ["stereotype"], "Q3": ["objectification"], "Q4": ["stereotype", "violence"],
           "Q5": ["shaming"], "Q6": ["stereotype"], "Q7": ["stereotype"], "Q8": ["stereotype"], "Q9": ["shaming"],
           "Q10": ["violence"], "Q11": ["stereotype"], "Q12": ["objectification"]}
CATS = ["shaming", "stereotype", "objectification", "violence"]


def main():
    from sklearn.linear_model import LogisticRegression
    train = C.load("mami_train")
    z = np.load(os.path.join(FEAT, "mami_train.npz"), allow_pickle=False)
    assert list(z["ids"]) == [r["id"] for r in train]
    X = np.concatenate([z["v"], z["u_text_norm"]], 1).astype(np.float32)
    # the tuning half of the training sample is left out of the classifiers, as in the reported scores
    sample = load_sample()
    tune_ids = {r["id"] for r in sample if r["half"] == "tuning"}
    fit = np.array([r["id"] not in tune_ids for r in train])
    clfs = {}
    for c in CATS:
        y = np.array([r[c] for r in train])
        clfs[c] = LogisticRegression(C=0.5, class_weight="balanced", max_iter=3000).fit(X[fit], y[fit])
        print(f"  {c}: trained on {int(fit.sum())} memes, {int(y[fit].sum())} positive", flush=True)

    def scores(Xc):
        P = {c: clfs[c].predict_proba(Xc)[:, 1] for c in CATS}
        return np.stack([np.max([P[c] for c in PARENTS[q]], 0) for q in QUERIES], 1).astype(np.float32)

    out_dir = os.path.join(ROOT, "results", "raw"); os.makedirs(out_dir, exist_ok=True)
    # test set
    zt = np.load(os.path.join(FEAT, "mami_test.npz"), allow_pickle=False)
    Xt = np.concatenate([zt["v"], zt["u_text_norm"]], 1).astype(np.float32)
    np.savez(os.path.join(out_dir, "b7_category_test.npz"), ids=zt["ids"], scores=scores(Xt))
    print(f"[category] test scores -> {out_dir}/b7_category_test.npz", flush=True)


if __name__ == "__main__":
    main()

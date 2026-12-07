"""Rule induction and ranking tuning.

    greedy_dnf(frame, Y, calib)                    one greedy DNF per query over the columns of `frame`
    tuned_dnf(rules, frame, Y, train_m, ...)       thresholds and clause weights tuned by a pairwise ranking loss
    logreg_scores(X, Y, train_m)                   a logistic regression per query, for the linear heads
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "external"), os.path.join(ROOT, "code", "rules"), os.path.join(ROOT, "code", "eval")):
    sys.path.insert(0, p)
from nesy import config  # noqa: E402
from nesy.symbolic import rule_induction as ri  # noqa: E402
import dnf  # noqa: E402
from induce_rules import QUERIES  # noqa: E402

FEAT = os.path.join(ROOT, "features")
OUT = os.path.join(ROOT, "results", "derived")


def logreg_scores(X, Y, train_m, C=1.0):
    from sklearn.linear_model import LogisticRegression
    out = np.zeros((len(X), Y.shape[1]), np.float32)
    for qi in range(Y.shape[1]):
        y = Y[:, qi]
        if y[train_m].sum() < 5:
            continue
        clf = LogisticRegression(C=C, class_weight="balanced", max_iter=3000).fit(X[train_m], y[train_m])
        out[:, qi] = clf.predict_proba(X)[:, 1]
    return out


def greedy_dnf(frame, Y, calib):
    rules = {}
    for qi, q in enumerate(QUERIES):
        config.LABEL_TO_IDX[q] = 1
        rs, _, _ = ri.induce(frame, Y[:, qi], calib, emotion=None, classes=[q], save=False)
        rules[q] = [{k: v for k, v in cl.items() if k != "idx"} for cl in rs[q]]
    return rules


def tuned_dnf(rules, frame, Y, train_m, tau=0.1, steps=300, lr=0.02, seed=0, cut_bounds=None):
    """Tune per-literal cut shifts and per-clause weights of the greedy DNF by a pairwise ranking loss.
    cut_bounds: optional {column: (lo, hi)}; each tuned cut is clamped into its column's interval after every step so
    no literal becomes vacuous (a cut below every document's value explains nothing; see results/derived/eval/rule_audit_gold_both.md)."""
    import torch
    torch.manual_seed(seed)
    X = torch.tensor(frame.to_numpy(np.float32))
    colpos = {c: j for j, c in enumerate(frame.columns)}
    out = np.zeros((len(frame), len(QUERIES)), np.float32)
    tuned = {}
    for qi, q in enumerate(QUERIES):
        cls = rules.get(q, [])
        if not cls:
            continue
        lits = [[dnf.parse(l) for l in cl["literals"]] for cl in cls]
        cuts0 = [torch.tensor([c for _, c, _ in cl]) for cl in lits]
        shifts = [torch.zeros(len(cl), requires_grad=True) for cl in lits]
        logw = torch.tensor([float(np.log(max(cl["precision"], 1e-3))) for cl in cls], requires_grad=True)
        cols = [[colpos[f] for f, _, _ in cl] for cl in lits]
        negs = [torch.tensor([float(n) for _, _, n in cl]) for cl in lits]
        if cut_bounds is not None:
            lo_s = [torch.tensor([cut_bounds[f][0] for f, _, _ in cl]) - c0 for cl, c0 in zip(lits, cuts0)]
            hi_s = [torch.tensor([cut_bounds[f][1] for f, _, _ in cl]) - c0 for cl, c0 in zip(lits, cuts0)]

        def score(idx):
            nf = torch.ones(len(idx), dtype=torch.float64)
            for ci in range(len(cls)):
                x = X[idx][:, cols[ci]].double()
                s = torch.sigmoid((x - (cuts0[ci] + shifts[ci]).double()) / tau)
                s = torch.where(negs[ci].bool(), 1 - s, s)
                sat = s.prod(1)
                nf = nf * (1 - torch.sigmoid(logw[ci]).double() * sat)
            return 1 - nf

        y = Y[:, qi]
        pos = np.where(train_m & (y == 1))[0]; neg = np.where(train_m & (y == 0))[0]
        if len(pos) < 5:
            continue
        opt = torch.optim.Adam(shifts + [logw], lr=lr)
        rng = np.random.default_rng(seed)
        for _ in range(steps):
            p = torch.tensor(rng.choice(pos, 64)); n = torch.tensor(rng.choice(neg, 64))
            loss = -torch.log(torch.sigmoid((score(p) - score(n)) * 10) + 1e-9).mean() \
                   + 1e-2 * sum((s ** 2).sum() for s in shifts)
            opt.zero_grad(); loss.backward(); opt.step()
            if cut_bounds is not None:
                with torch.no_grad():
                    for s, lo, hi in zip(shifts, lo_s, hi_s):
                        s.copy_(torch.maximum(torch.minimum(s, hi), lo))
        with torch.no_grad():
            out[:, qi] = score(torch.arange(len(frame))).float().numpy()
        tuned[q] = [{"literals": [f"{'NOT ' if n else ''}{f}>{c + float(s):.3f}" for (f, c, n), s in zip(cl, sh.detach())],
                     "weight": float(torch.sigmoid(w))} for cl, sh, w in zip(lits, shifts, logw.detach())]
    return out, tuned

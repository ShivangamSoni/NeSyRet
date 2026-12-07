"""Shared helpers of the rule experiments: the twelve query identifiers and texts, the 2,000-meme
training sample, and the evaluation of a score matrix against a set of grades.

    load_sample()                          benchmark/train_sample.jsonl (half = induction | tuning)
    evaluate(scores, grades, expl, ids)    per-query and macro metrics of an N x 12 score matrix
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nesy = os.path.join(ROOT, "external")
for p in (nesy, os.path.join(ROOT, "code", "rules"), os.path.join(ROOT, "code", "eval"), os.path.join(ROOT, "code", "features")):
    if p not in sys.path:
        sys.path.insert(0, p)

from nesy import config  # noqa: E402
config.CLIP_MODEL = "openai/clip-vit-large-patch14"
from nesy.symbolic import rule_induction as ri  # noqa: E402
from nesy.symbolic.concept_layer import ConceptBank, _unit  # noqa: E402
import dnf  # noqa: E402
import metrics as M  # noqa: E402

QUERIES = [f"Q{i}" for i in range(1, 13)]
QTEXT = {q["id"]: q["text"] for q in json.load(open(os.path.join(ROOT, "benchmark", "queries.json"), encoding="utf-8"))["queries"]}
CONC = os.path.join(ROOT, "features", "concepts")
BANK = os.path.join(ROOT, "features", "concept_bank")
RULES = os.path.join(ROOT, "features", "rules")
TAUS = (0.02, 0.05, 0.10)


def load_sample():
    return [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "train_sample.jsonl"), encoding="utf-8") if l.strip()]


def evaluate(scores, grades, expl, ids, k_tag):
    """scores (N x 12) on rows `ids`; returns per-query metric dict and macro means."""
    per = {}
    for qi, q in enumerate(QUERIES):
        g = np.array([grades.get((i, q), 0) for i in ids])
        imp = np.array([expl.get((i, q)) == "implicit" for i in ids])
        per[q] = M.all_metrics(g, scores[:, qi], imp)
        per[q]["n_rel"] = int((g >= 1).sum())
        per[q]["n_implicit"] = int(((g >= 1) & imp).sum())
    keys = [k for k in per["Q1"] if not k.startswith("n_")]
    macro = {k: float(np.nanmean([per[q][k] for q in QUERIES])) for k in keys}
    return {"per_query": per, "macro": macro}

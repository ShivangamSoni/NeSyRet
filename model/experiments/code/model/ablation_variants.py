"""Vocabulary variants for the ablations of the reported model (used by code/model/gold_systems.py).

    load_prompts(*keys)                   prompt sets: "blind" (the reported union), "A", "B" (one writer each),
                                          "author" (written by the pipeline's author after seeing the data)
    random_columns(U, V, bank, K, rng)    K random unit directions in CLIP space instead of the mined concepts
    max_columns(tag, coll, ids)           bank scores as the maximum over modalities (no text/image split)
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "model"))
from freeze import (prompt_columns, bank_columns, clip_arrays, TAG, TAU, STEPS, WIDTH, FEAT, ConceptBank, _unit, dnf,  # noqa: E402
                    load_sample, QUERIES, evaluate, ri, greedy_dnf, tuned_dnf)

SCORES = os.path.join(ROOT, "results", "raw", "scores", "mami_test")
PROMPT_FILES = {"blind": "features/prompts/predicates_blind_union.json", "author": "features/prompts/predicates.json",
                "A": "benchmark/prompt_sets/prompts_rewrite_A.json", "B": "benchmark/prompt_sets/prompts_rewrite_B.json"}


def load_prompts(*keys):
    sets = [json.load(open(os.path.join(ROOT, PROMPT_FILES[k]), encoding="utf-8")) for k in keys]
    return {q: sum((s[q] for s in sets), []) for q in QUERIES}


def random_columns(U, V, bank, K, rng):
    R = _unit(rng.standard_normal((K, U.shape[1])).astype(np.float32))
    Uc, Vc = _unit(_unit(U) - bank.mu_t), _unit(_unit(V) - bank.mu_i)
    return pd.DataFrame({**{f'concept:"rand{j}@txt"': (Uc @ R.T)[:, j] for j in range(K)}, **{f'concept:"rand{j}@img"': (Vc @ R.T)[:, j] for j in range(K)}})


def max_columns(tag, coll, ids=None):
    z = np.load(os.path.join(FEAT, "concepts", tag, f"{coll}.npz"), allow_pickle=False)
    S = z["scores"]
    if ids is not None:
        pos = {str(i): n for n, i in enumerate(z["ids"])}; S = S[[pos[i] for i in ids]]
    return pd.DataFrame(S, columns=[f'concept:"{n}"' for n in z["names"]])

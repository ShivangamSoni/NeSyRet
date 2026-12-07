"""Vocabulary helpers and the constants of the recipe.

Vocabulary: the concept bank `mami_l14g_k200` (text-side and image-side scores) and the prompt
predicates of features/prompts/predicates_blind_union.json. Recipe: DNF of at most 5 clauses,
cut shifts and clause weights tuned by the pairwise ranking loss (tau 0.1, 300 steps).

    prompt_columns(bank, U, V, prompts)    prompt predicates of a collection, text and image side
    bank_columns(tag, coll, ids)           concept predicates of a collection, text and image side
    clip_arrays(coll, text_field, ids)     cached CLIP image and text embeddings
    load_blind_prompts()                   the 96 prompt phrases of the reported model
"""
import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "external"), os.path.join(ROOT, "code", "rules"), os.path.join(ROOT, "code", "eval"),
          os.path.join(ROOT, "code", "model")):
    sys.path.insert(0, p)
from nesy import config  # noqa: E402
config.CLIP_MODEL = "openai/clip-vit-large-patch14"
from nesy.symbolic import rule_induction as ri  # noqa: E402
from nesy.symbolic.concept_layer import ConceptBank, _unit  # noqa: E402
import dnf  # noqa: E402
from induce_rules import load_sample, QUERIES, evaluate  # noqa: E402
from explore import greedy_dnf, tuned_dnf  # noqa: E402

FEAT = os.path.join(ROOT, "features")
# Concept bank of the reported model, mined with the human training judgments. BANK_TAG overrides it
# (the held-out vocabulary of code/model/heldout_clauses.py is mami_l14h_k200).
TAG = os.environ.get("BANK_TAG", "mami_l14g_k200")
TAU, STEPS, WIDTH = 0.1, 300, (5, 4)
PROMPTS_FILE = os.path.join(FEAT, "prompts", "predicates_blind_union.json")


def load_blind_prompts():
    """The prompt phrases of the reported model: the union of the two blind sets, eight per query."""
    return json.load(open(PROMPTS_FILE, encoding="utf-8"))


def prompt_columns(bank, U, V, prompts):
    from nesy.encoders.clip_encoder import encode_texts
    names, texts = [], []
    for q, ps in prompts.items():
        for p in ps:
            names.append(f"{q}:{p}"); texts.append(p)
    Pc = _unit(_unit(encode_texts(texts)) - bank.mu_t)
    Uc, Vc = _unit(_unit(U) - bank.mu_t), _unit(_unit(V) - bank.mu_i)
    return pd.DataFrame({**{f'concept:"{n}@txt"': (Uc @ Pc.T)[:, j] for j, n in enumerate(names)},
                         **{f'concept:"{n}@img"': (Vc @ Pc.T)[:, j] for j, n in enumerate(names)}})


def bank_columns(tag, coll, ids=None):
    z = np.load(os.path.join(FEAT, "concepts", tag, f"{coll}.npz"), allow_pickle=False)
    names = [str(n) for n in z["names"]]
    St, Si = z["scores_txt"], z["scores_img"]
    if ids is not None:
        pos = {str(i): n for n, i in enumerate(z["ids"])}
        rows = [pos[i] for i in ids]; St, Si = St[rows], Si[rows]
    return pd.DataFrame(np.concatenate([St, Si], 1),
                        columns=[f'concept:"{n}@txt"' for n in names] + [f'concept:"{n}@img"' for n in names]), [str(i) for i in z["ids"]]


def clip_arrays(coll, text_field, ids=None):
    z = np.load(os.path.join(FEAT, "clip-large-p14", f"{coll}.npz"), allow_pickle=False)
    V, U = z["v"].astype(np.float32), z[text_field].astype(np.float32)
    if ids is not None:
        pos = {str(i): n for n, i in enumerate(z["ids"])}
        rows = [pos[i] for i in ids]; V, U = V[rows], U[rows]
    return V, U

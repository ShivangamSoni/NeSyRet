"""Predicate frames of a collection: the CLIP predicates (concept bank + prompt predicates, text and image
side) and the fifty VLM attributes.

    clip_frame(coll, ids)     562 CLIP predicates of "mami_test" or of the given training memes
    attr_frame(coll, ids)     the attribute answers in results/raw/vlm_attr_gemma-4-31b-it_<coll>.jsonl
"""
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
sys.path.insert(0, os.path.join(ROOT, "code", "model"))
from score_systems import collection_inputs, FEAT, TAG, ConceptBank, prompt_columns, bank_columns, clip_arrays  # noqa: E402
from freeze import load_blind_prompts  # noqa: E402

ATTR_FILE = os.path.join(ROOT, "results", "raw", "vlm_attr_gemma-4-31b-it_{coll}.jsonl")


def clip_frame(coll, ids=None):
    prompts = load_blind_prompts()
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    if coll == "mami_test":
        cids, _, _, V, U, bank_coll, _ = collection_inputs("mami_test", "ocr")
        fb, _ = bank_columns(TAG, bank_coll)
    else:
        V, U = clip_arrays("mami_train", "u_text_norm", ids); fb, _ = bank_columns(TAG, "mami_train", ids); cids = ids
    return pd.concat([fb, prompt_columns(bank, U, V, prompts)], axis=1), list(cids)


def attr_frame(coll, ids):
    path = ATTR_FILE.format(coll={"mami_test": "test"}.get(coll, coll))
    at = {}
    for l in open(path, encoding="utf-8"):
        r = json.loads(l)
        if r["status"] == "ok":
            at[r["id"]] = r["attrs"]
    keys = sorted(next(iter(at.values())))
    names = json.load(open(os.path.join(ROOT, "code", "vlm_predicates", "attributes.json"), encoding="utf-8"))["attributes"]
    X = np.array([[at[i][k] if i in at else 0 for k in keys] for i in ids], np.float32)
    return pd.DataFrame(X, columns=[f'concept:"attr:{k} {names[k][:40]}"' for k in keys]), sum(i in at for i in ids)

"""Access to the dataset directory: queries, guideline cards, collections, judgments and caches.

Meme identifiers are "<split>/<file_name>" ("test/15236.jpg", "train/404.jpg") because a few
file names repeat across the MAMI splits. Images are read from the MAMI distribution under
config.MAMI (test/ and TRAINING/), which is not part of the release.
"""
import json
import os
import re

import numpy as np
import pandas as pd

from . import config
from .textnorm import normalize


def _rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


# ---------------------------------------------------------------- queries and cards
def queries():
    """The twelve clauses as stored in dataset/queries.json (id, text, grade criteria)."""
    return json.load(open(os.path.join(config.DATASET, "queries.json"), encoding="utf-8"))["queries"]


def query_text():
    return {q["id"]: q["text"] for q in queries()}


def grade2_targets():
    """Definition plus the guideline card's grade-2 criteria, the router's target text."""
    txt = open(os.path.join(config.DATASET, "guideline.md"), encoding="utf-8").read()
    qt = query_text(); out = {}
    for q in config.QUERIES:
        m = re.search(rf"^### {q}\. .*?$(.*?)(?=^###? |\Z)", txt, re.S | re.M)
        g2 = [l for l in (m.group(1) if m else "").splitlines() if l.strip().startswith("- **2:**")]
        out[q] = qt[q] + ". " + " ".join(l.replace("- **2:**", "").strip() for l in g2)
    return out


# ---------------------------------------------------------------- collections
def image_path(meme_id):
    split, fn = meme_id.split("/", 1)
    return os.path.join(config.MAMI, "test" if split == "test" else "TRAINING", fn)


def test_collection():
    """The 1,000 MAMI test memes (dataset/pool.jsonl), in the fixed collection order."""
    rows = _rows(os.path.join(config.DATASET, "pool.jsonl"))
    for r in rows:
        r["id"] = f"test/{r['file_name']}"; r["path"] = image_path(r["id"])
        r["text_norm"] = normalize(r.get("text", ""))
    return rows


def train_sample():
    """The 2,000-meme training sample (dataset/train_sample.jsonl); `half` is induction or tuning."""
    rows = _rows(os.path.join(config.DATASET, "train_sample.jsonl"))
    for r in rows:
        r["path"] = image_path(r["id"]); r["text_norm"] = normalize(r.get("text", ""))
    return rows


def mami_train_rows():
    """All 10,000 MAMI training memes with their category labels, read from the MAMI distribution
    (needed only to rebuild the concept bank)."""
    df = pd.read_csv(os.path.join(config.MAMI, "TRAINING", "training.csv"), sep="\t", encoding="utf-8-sig")
    col = next(c for c in df.columns if "transcription" in c.lower())
    out = []
    for _, r in df.iterrows():
        t = "" if pd.isna(r[col]) else str(r[col])
        out.append({"id": f"train/{r.file_name}", "file_name": str(r.file_name), "path": os.path.join(config.MAMI, "TRAINING", str(r.file_name)),
                    "text": t, "text_norm": normalize(t), "misogynous": int(r.misogynous), "shaming": int(r.shaming),
                    "stereotype": int(r.stereotype), "objectification": int(r.objectification), "violence": int(r.violence)})
    return out


def attach_text(rows):
    """Fill the `text` field of pool/train rows from the MAMI csv files when the release copy has none."""
    if all(r.get("text") for r in rows):
        return rows
    texts = {}
    for split, sub, fn in (("test", "test", "Test.csv"), ("train", "TRAINING", "training.csv")):
        p = os.path.join(config.MAMI, sub, fn)
        if os.path.isfile(p):
            df = pd.read_csv(p, sep="\t", encoding="utf-8-sig"); col = next(c for c in df.columns if "transcription" in c.lower())
            texts[split] = dict(zip(df["file_name"].astype(str), df[col].fillna("").astype(str)))
    for r in rows:
        split, fn = r["id"].split("/", 1)
        if not r.get("text") and split in texts:
            r["text"] = texts[split].get(fn, ""); r["text_norm"] = normalize(r["text"])
    return rows


# ---------------------------------------------------------------- judgments
def load_qrels(path=None):
    """-> grades {(id, query): 0/1/2}, explicitness {(id, query): 'explicit'|'implicit'|None} for the test collection."""
    path = path or os.path.join(config.DATASET, "qrels", "qrels_test.jsonl")
    grades, expl = {}, {}
    for r in _rows(path):
        k = (f"test/{r['file_name']}", r["query"]); grades[k] = int(r["grade"]); expl[k] = r.get("explicitness")
    return grades, expl


def train_labels():
    """Human grades on the training split: {(train/<file>, query): grade}; unjudged pairs are absent (they count as 0)."""
    return {(f"train/{r['file_name']}", r["query"]): int(r["grade"]) for r in _rows(os.path.join(config.DATASET, "qrels", "qrels_train.jsonl"))}


def label_matrix(ids, labels):
    """N x 12 binary matrix: grade >= 1 is a positive."""
    return np.array([[1 if labels.get((i, q), 0) >= 1 else 0 for q in config.QUERIES] for i in ids], int)


# ---------------------------------------------------------------- caches
def cache_path(kind, coll):
    return os.path.join(config.CACHE, f"{kind}_{coll}." + ("npz" if kind == "clip" else "jsonl"))


def load_captions(coll):
    p = cache_path("captions", coll)
    return {r["id"]: r["caption"] for r in _rows(p)} if os.path.isfile(p) else {}


def load_clip(coll, ids=None, text_field="u_text_norm"):
    """-> (ids, V image embeddings, U text embeddings), rows reordered to `ids` when given."""
    z = np.load(cache_path("clip", coll), allow_pickle=False)
    zid = [str(i) for i in z["ids"]]; V, U = z["v"].astype(np.float32), z[text_field].astype(np.float32)
    if ids is not None:
        pos = {i: n for n, i in enumerate(zid)}; rows = [pos[i] for i in ids]; return list(ids), V[rows], U[rows]
    return zid, V, U


def load_attributes(coll):
    """-> {id: {A01: 0/1, ...}} from the attribute model's output file."""
    p = cache_path("attributes", coll); out = {}
    if os.path.isfile(p):
        for r in _rows(p):
            if r.get("status") == "ok" and r.get("attrs"):
                out[r["id"]] = r["attrs"]
    return out

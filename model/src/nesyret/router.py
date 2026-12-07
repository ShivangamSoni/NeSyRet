"""Routing a query typed in an analyst's own words to one of the stored clauses.

A sentence encoder (all-mpnet-base-v2, mean pooling) embeds the query and each clause's target
text (definition plus the guideline card's grade-2 criteria). The query is routed to the closest
clause when the cosine is at least `min_cosine` and the margin to the runner-up at least
`min_margin`; otherwise it is refused, so a query no clause covers gets no list rather than
the wrong one. Thresholds are read from artifacts/router.json and were fixed before any
evaluation paraphrase existed.
"""
import json
import os

import numpy as np

from . import config, data

ENCODER = "sentence-transformers/all-mpnet-base-v2"


def _unit(X):
    X = np.asarray(X, np.float32); return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-8)


def encode(texts, name=ENCODER):
    import torch
    from transformers import AutoModel, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(name); mod = AutoModel.from_pretrained(name).eval(); out = []
    with torch.no_grad():
        for i in range(0, len(texts), 32):
            b = tok(texts[i:i + 32], padding=True, truncation=True, max_length=384, return_tensors="pt")
            h = mod(**b).last_hidden_state; m = b["attention_mask"].unsqueeze(-1).float()
            out.append(((h * m).sum(1) / m.sum(1)).numpy())
    return _unit(np.concatenate(out))


class Router:
    def __init__(self, artifacts=None):
        p = os.path.join(artifacts or config.ARTIFACTS, "router.json")
        cfg = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
        self.min_cosine = float(cfg.get("min_cosine", 0.40)); self.min_margin = float(cfg.get("min_margin", 0.02))
        self.encoder = cfg.get("encoder", ENCODER); targets = data.grade2_targets()
        self.T = encode([targets[q] for q in config.QUERIES], self.encoder)

    def route(self, text):
        e = encode([text], self.encoder); sims = (e @ self.T.T)[0]; o = np.argsort(-sims)
        q, s, margin = config.QUERIES[o[0]], float(sims[o[0]]), float(sims[o[0]] - sims[o[1]])
        ok = s >= self.min_cosine and margin >= self.min_margin
        return {"query": q if ok else None, "best": q, "runner_up": config.QUERIES[o[1]], "cosine": s, "margin": margin}

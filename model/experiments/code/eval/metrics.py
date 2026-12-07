"""Ranking metrics for one query.

grades: array of 0/1/2 relevance for every document in the collection (graded).
scores: system scores, higher is better. Ties broken by document order (stable), which
        is pessimistic for systems that emit many equal scores (hard rule firing does).

ndcg(k)          gain = grade, discount 1/log2(rank+1), ideal from sorted grades
ap               binary relevance (grade >= 1), average precision over the full ranking
rr               reciprocal rank of the first grade >= 1
recall(k)        fraction of grade >= 1 documents in the top k
precision(k)
subset_recall(k, mask)   recall at k restricted to a document subset (e.g. implicit-relevant)
"""
import numpy as np


def _order(scores):
    return np.argsort(-np.asarray(scores, dtype=np.float64), kind="stable")


def ndcg(grades, scores, k=10):
    g = np.asarray(grades, dtype=np.float64)
    o = _order(scores)[:k]
    disc = 1.0 / np.log2(np.arange(2, len(o) + 2))
    dcg = float((g[o] * disc).sum())
    ideal = np.sort(g)[::-1][:k]
    idcg = float((ideal * (1.0 / np.log2(np.arange(2, len(ideal) + 2)))).sum())
    return dcg / idcg if idcg > 0 else 0.0


def ap(grades, scores):
    rel = np.asarray(grades) >= 1
    if rel.sum() == 0:
        return 0.0
    o = _order(scores)
    hits, s = 0, 0.0
    for i, d in enumerate(o, 1):
        if rel[d]:
            hits += 1
            s += hits / i
    return s / rel.sum()


def rr(grades, scores):
    rel = np.asarray(grades) >= 1
    for i, d in enumerate(_order(scores), 1):
        if rel[d]:
            return 1.0 / i
    return 0.0


def recall(grades, scores, k=20):
    rel = np.asarray(grades) >= 1
    if rel.sum() == 0:
        return 0.0
    return float(rel[_order(scores)[:k]].sum() / rel.sum())


def precision(grades, scores, k=10):
    rel = np.asarray(grades) >= 1
    return float(rel[_order(scores)[:k]].sum() / k)


def subset_recall(grades, scores, mask, k=20):
    """Recall at k over the documents where mask is True and grade >= 1."""
    rel = (np.asarray(grades) >= 1) & np.asarray(mask, bool)
    if rel.sum() == 0:
        return float("nan")
    return float(rel[_order(scores)[:k]].sum() / rel.sum())


def all_metrics(grades, scores, implicit_mask=None):
    m = {"ndcg@10": ndcg(grades, scores, 10), "ndcg@20": ndcg(grades, scores, 20),
         "ap": ap(grades, scores), "rr": rr(grades, scores),
         "r@20": recall(grades, scores, 20), "r@50": recall(grades, scores, 50), "p@10": precision(grades, scores, 10)}
    if implicit_mask is not None:
        m["implicit_r@20"] = subset_recall(grades, scores, implicit_mask, 20)
        m["explicit_r@20"] = subset_recall(grades, scores, ~np.asarray(implicit_mask, bool), 20)
    return m

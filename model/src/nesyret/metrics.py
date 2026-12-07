"""Ranking metrics for one query, and the tie-averaged evaluation of a score matrix.

grades: 0/1/2 relevance for every document in the collection; scores: higher is better.
Ties are broken by document order, so every metric is averaged over random permutations of the
documents (config.DRAWS draws) by `evaluate`, as in the paper.
"""
import numpy as np

from . import config


def _order(scores):
    return np.argsort(-np.asarray(scores, dtype=np.float64), kind="stable")


def ndcg(grades, scores, k=10):
    g = np.asarray(grades, dtype=np.float64); o = _order(scores)[:k]
    disc = 1.0 / np.log2(np.arange(2, len(o) + 2)); dcg = float((g[o] * disc).sum())
    ideal = np.sort(g)[::-1][:k]; idcg = float((ideal * (1.0 / np.log2(np.arange(2, len(ideal) + 2)))).sum())
    return dcg / idcg if idcg > 0 else 0.0


def ap(grades, scores):
    rel = np.asarray(grades) >= 1
    if rel.sum() == 0:
        return 0.0
    hits, s = 0, 0.0
    for i, d in enumerate(_order(scores), 1):
        if rel[d]:
            hits += 1; s += hits / i
    return s / rel.sum()


def rr(grades, scores):
    rel = np.asarray(grades) >= 1
    for i, d in enumerate(_order(scores), 1):
        if rel[d]:
            return 1.0 / i
    return 0.0


def recall(grades, scores, k=20):
    rel = np.asarray(grades) >= 1
    return float(rel[_order(scores)[:k]].sum() / rel.sum()) if rel.sum() else 0.0


def precision(grades, scores, k=10):
    rel = np.asarray(grades) >= 1
    return float(rel[_order(scores)[:k]].sum() / k)


def subset_recall(grades, scores, mask, k=20):
    rel = (np.asarray(grades) >= 1) & np.asarray(mask, bool)
    return float(rel[_order(scores)[:k]].sum() / rel.sum()) if rel.sum() else float("nan")


def all_metrics(grades, scores, implicit_mask=None):
    m = {"ndcg@10": ndcg(grades, scores, 10), "ndcg@20": ndcg(grades, scores, 20), "ap": ap(grades, scores), "rr": rr(grades, scores),
         "r@20": recall(grades, scores, 20), "r@50": recall(grades, scores, 50), "r@100": recall(grades, scores, 100), "p@10": precision(grades, scores, 10)}
    if implicit_mask is not None:
        imp = np.asarray(implicit_mask, bool); g = np.asarray(grades); s = np.asarray(scores); rel = g >= 1
        m["implicit_r@20"] = subset_recall(g, s, imp, 20); m["explicit_r@20"] = subset_recall(g, s, ~imp, 20)
        keep_i, keep_e = ~(rel & ~imp), ~(rel & imp)      # the other kind's relevant documents removed from the collection
        m["ndcg@10_implicit_only"] = ndcg(g[keep_i], s[keep_i], 10) if (rel & imp).any() else float("nan")
        m["ndcg@10_explicit_only"] = ndcg(g[keep_e], s[keep_e], 10) if (rel & ~imp).any() else float("nan")
    return m


def evaluate(scores, ids, grades, expl, draws=config.DRAWS, seed=0):
    """scores: N x 12 over `ids`. -> {"per_query": {q: metrics}, "macro": metrics}, each metric the mean over `draws`
    random tie-breaking orders (draws=0: a single stable order)."""
    rng = np.random.default_rng(seed); per = {}
    for qi, q in enumerate(config.QUERIES):
        g = np.array([grades.get((i, q), 0) for i in ids]); imp = np.array([expl.get((i, q)) == "implicit" for i in ids]); s = scores[:, qi]
        acc = {}
        for _ in range(max(draws, 1)):
            perm = rng.permutation(len(g)) if draws else np.arange(len(g))
            for k, v in all_metrics(g[perm], s[perm], imp[perm]).items():
                acc.setdefault(k, []).append(v)
        per[q] = {k: float(np.nanmean(v)) for k, v in acc.items()}
        per[q]["n_rel"] = int((g >= 1).sum()); per[q]["n_implicit"] = int(((g >= 1) & imp).sum())
    keys = [k for k in per["Q1"] if not k.startswith("n_")]
    return {"per_query": per, "macro": {k: float(np.nanmean([per[q][k] for q in config.QUERIES])) for k in keys}}

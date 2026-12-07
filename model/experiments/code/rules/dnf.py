"""Hard and soft evaluation of induced DNF rule sets over a concept-score frame.

A rule set (from nesy.symbolic.rule_induction.induce) is
    {query: [ {"literals": ['concept:"kitchen-women-meme">0.113', 'NOT concept:"..">0.05'],
               "precision": 0.83, "recall": 0.41, "support": 57}, ... ]}

hard(rule_sets, frame)        -> fired (N x Q bool), trigger (N x Q, best fired clause precision)
soft(rule_sets, frame, tau)   -> score (N x Q float): precision-weighted noisy-OR over clauses of
                                  the product over literals of sigmoid((x - cut) / tau)
                                  (1 - sigmoid for negated literals). Graded, so it ranks.
Explanations use the hard evaluation: the literals that actually fired.
"""
import re

import numpy as np

_LIT = re.compile(r'^(NOT )?(concept:"[^"]*")>(-?\d+\.\d+)$')


def parse(name):
    m = _LIT.match(name.strip())
    if not m:
        raise ValueError(f"unparseable literal {name!r}")
    return m.group(2), float(m.group(3)), bool(m.group(1))


def _col(frame, feat):
    if feat not in frame.columns:
        raise KeyError(f"{feat} not in frame")
    return frame[feat].to_numpy(dtype=np.float32)


def hard(rule_sets, frame, queries):
    N = len(frame)
    fired = np.zeros((N, len(queries)), bool)
    trig = np.zeros((N, len(queries)), np.float32)
    for j, q in enumerate(queries):
        for cl in rule_sets.get(q, []):
            f = np.ones(N, bool)
            for lit in cl["literals"]:
                feat, cut, neg = parse(lit)
                v = _col(frame, feat) > cut
                f &= (~v if neg else v)
            fired[:, j] |= f
            trig[:, j] = np.where(f, np.maximum(trig[:, j], cl["precision"]), trig[:, j])
    return fired, trig


def soft(rule_sets, frame, queries, tau=0.05):
    N = len(frame)
    out = np.zeros((N, len(queries)), np.float32)
    for j, q in enumerate(queries):
        not_fired = np.ones(N, np.float64)
        for cl in rule_sets.get(q, []):
            sat = np.ones(N, np.float64)
            for lit in cl["literals"]:
                feat, cut, neg = parse(lit)
                s = 1.0 / (1.0 + np.exp(-(_col(frame, feat) - cut) / tau))
                sat *= (1.0 - s) if neg else s
            not_fired *= 1.0 - float(cl["precision"]) * sat
        out[:, j] = 1.0 - not_fired
    return out


def explain(rule_sets, frame, queries, row):
    """Fired clauses for one row, as readable strings."""
    fired, _ = hard(rule_sets, frame.iloc[[row]], queries)
    out = {}
    for j, q in enumerate(queries):
        if fired[0, j]:
            out[q] = [" AND ".join(cl["literals"]) + f"  (p={cl['precision']:.2f})"
                      for cl in rule_sets.get(q, [])
                      if all(((_col(frame.iloc[[row]], parse(l)[0]) > parse(l)[1])[0] != parse(l)[2]) for l in cl["literals"])]
    return out


def render(rule_sets, queries):
    lines = []
    for q in queries:
        cls = rule_sets.get(q, [])
        lines.append(f"{q}: {len(cls)} clause(s)")
        for i, cl in enumerate(cls, 1):
            lines.append(f"  {i}. " + " AND ".join(cl["literals"]) +
                         f"   [p={cl['precision']:.2f} r={cl.get('recall', float('nan')):.2f} n={cl.get('support', '?')}]")
    return "\n".join(lines)

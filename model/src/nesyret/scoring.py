"""Scoring a predicate frame with a formula, and reading the explanation off it.

A formula (one per clause/query) is a list of clauses; a clause has `literals` and a `weight`:
    {"literals": ['concept:"kitchen-woman-women@txt">0.074', 'NOT concept:"...@img">-0.051'], "weight": 0.66}
A literal compares a named predicate with a cut; an attribute literal 'concept:"attr:A07 ...">0.000'
reads as "the attribute is present" (the model returns 0 or 1).

soft(formulas, frame)  the score that ranks: a weighted noisy-OR over clauses of the product over
                       literals of sigmoid((x - cut) / tau), 1 - sigmoid for a negated literal
hard(formulas, frame)  which clauses fire (every literal true); used only for explanations
The RuleModel class loads a trained model from its artefact directory, builds the frame for a
collection from the caches, scores it and explains a result.
"""
import json
import os
import re

import numpy as np
import pandas as pd

from . import config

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


def soft(formulas, frame, tau=config.TAU):
    N = len(frame); out = np.zeros((N, len(config.QUERIES)), np.float32)
    for j, q in enumerate(config.QUERIES):
        not_fired = np.ones(N, np.float64)
        for cl in formulas.get(q, []):
            sat = np.ones(N, np.float64)
            for lit in cl["literals"]:
                feat, cut, neg = parse(lit)
                s = 1.0 / (1.0 + np.exp(-(_col(frame, feat) - cut) / tau))
                sat *= (1.0 - s) if neg else s
            not_fired *= 1.0 - float(cl["weight"]) * sat
        out[:, j] = 1.0 - not_fired
    return out


def hard(formulas, frame):
    """-> fired (N x 12 bool), trigger (N x 12: the heaviest fired clause's weight)."""
    N = len(frame); fired = np.zeros((N, len(config.QUERIES)), bool); trig = np.zeros((N, len(config.QUERIES)), np.float32)
    for j, q in enumerate(config.QUERIES):
        for cl in formulas.get(q, []):
            f = np.ones(N, bool)
            for lit in cl["literals"]:
                feat, cut, neg = parse(lit); v = _col(frame, feat) > cut; f &= (~v if neg else v)
            fired[:, j] |= f; trig[:, j] = np.where(f, np.maximum(trig[:, j], cl["weight"]), trig[:, j])
    return fired, trig


def render(formulas):
    lines = []
    for q in config.QUERIES:
        cls = formulas.get(q, []); lines.append(f"{q}: {len(cls)} clause(s)")
        for i, cl in enumerate(cls, 1):
            lines.append(f"  {i}. " + " AND ".join(cl["literals"]) + f"   [w={cl['weight']:.2f}]")
    return "\n".join(lines)


# ---------------------------------------------------------------- explanations in words
def strength(x, cut, neg, tau=config.TAU):
    s = 1.0 / (1.0 + np.exp(-(x - cut) / tau)); s = 1.0 - s if neg else s
    return ("strongly" if s >= 0.95 else "clearly" if s >= 0.75 else "weakly"), float(s)


def words(lit, x, attributes):
    """One literal and this meme's predicate value -> (sentence, satisfaction)."""
    feat, cut, neg = parse(lit); name = feat.split('"')[1]
    if name.startswith("attr:"):
        aid = name.split(" ")[0][5:]; present = (x > cut) != neg
        return (f"the attribute model, describing the meme, {'reported' if present else 'did not report'}: {attributes.get(aid, aid)}",
                1.0 if present == (not neg) else 0.0)
    pred, mod = name.rsplit("@", 1); qual, s = strength(x, cut, neg); side = "the image" if mod == "img" else "the text"
    body = f"resembles the phrase '{pred.split(':', 1)[1]}'" if re.match(r"Q\d+:", pred) else f"matches the concept '{pred}'"
    if neg:
        return f"{side} does not {body.replace('resembles', 'resemble').replace('matches', 'match')} ({qual} absent)", s
    return f"{side} {qual} {body}", s


class RuleModel:
    """A trained model: the concept bank, the prompt predicates, the attribute list and the tuned formulas."""

    def __init__(self, artifacts=None):
        from .bank import ConceptBank
        d = artifacts or config.ARTIFACTS; self.dir = d
        self.meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        self.bank = ConceptBank.from_files(os.path.join(d, "bank.npz"), os.path.join(d, "bank.json"))
        z = np.load(os.path.join(d, "prompts_clip.npz"), allow_pickle=False)
        self.prompt_names = [str(n) for n in z["names"]]; self.prompt_vecs = z["vectors"].astype(np.float32)
        self.attributes = json.load(open(os.path.join(d, "attributes.json"), encoding="utf-8"))["attributes"]
        self.formulas = [json.load(open(os.path.join(d, f"rules_seed{s}.json"), encoding="utf-8")) for s in self.meta["seeds"]]
        self.tau = float(self.meta.get("tau", config.TAU))

    # ---- frame
    def frame(self, V, U, attrs_by_id, ids):
        """The predicate frame: bank concepts (text side, image side), prompt predicates (text, image), attributes."""
        from .bank import bank_frame, prompt_frame
        from .attributes import attr_frame
        F = pd.concat([bank_frame(self.bank, U, V), prompt_frame(self.bank, U, V, self.prompt_names, self.prompt_vecs),
                       attr_frame(ids, attrs_by_id, self.attributes)], axis=1)
        assert list(F.columns) == self.meta["columns"], "frame columns differ from the trained model's"
        return F

    def frame_for(self, coll, ids=None):
        from . import data
        ids, V, U = data.load_clip(coll, ids); at = data.load_attributes(coll)
        missing = sum(1 for i in ids if i not in at)
        if missing:
            print(f"[frame] {missing}/{len(ids)} memes of {coll} have no attribute record; their attributes count as absent", flush=True)
        return self.frame(V, U, at, ids), ids

    # ---- scores and explanations
    def score(self, frame):
        """N x 12 scores: the mean over the tuning seeds' formulas."""
        return np.mean([soft(f, frame, self.tau) for f in self.formulas], 0)

    def explain(self, frame, row, query, seed=0):
        """The clauses of `query` that fire on `row` (the printed formula is the first seed's), heaviest first,
        each literal in words with a qualifier from the meme's own predicate value."""
        f = self.formulas[seed]; fr = frame.iloc[[row]]; out = []
        for cl in f.get(query, []):
            if all(((_col(fr, parse(l)[0]) > parse(l)[1])[0] != parse(l)[2]) for l in cl["literals"]):
                lits = [words(l, float(fr[parse(l)[0]].iloc[0]), self.attributes) for l in cl["literals"]]
                out.append({"weight": float(cl["weight"]), "literals": cl["literals"], "in_words": [w for w, _ in lits], "satisfaction": [round(s, 3) for _, s in lits]})
        return sorted(out, key=lambda c: -c["weight"])

    def formula_text(self, seed=0):
        return render(self.formulas[seed])

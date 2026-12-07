"""Stage 2 of dynamic rule induction: class-agnostic threshold calibration.

Replaces the legacy family-grid search (hand-chosen bounds, fixed 0.333 coverage
target, Kitchen special-casing, one threshold per predicate family) with a fully
data-driven calibrator that works for ANY class list and ANY predicate vocabulary
(hand-written or auto-generated):

  * candidate thresholds = quantiles of each predicate's train+val score
    distribution (bounds adapt to whatever cosine scale the encoder produces)
  * per-class thresholds: each class's rule gets its own operating point for all
    four predicate slots (woman_present, context, stereotype, text_stereotype)
  * objective: F_beta (beta=0.5, precision-leaning) of the class rule
        woman & context & (stereotype | text_stereotype)
    as a detector of the class on train+val -- rules stay sparse, precise
    evidence; coverage becomes an *outcome*, not a target

Output schema of evaluate() matches rules.evaluate(), so Path-B prediction, rule
precision, and the policy state all work unchanged downstream.

Run:  python -m nesy.symbolic.auto_calibrate
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from nesy import config
from nesy.symbolic.rules import META_RULE, RULE_OF_CLASS

AUTO_THRESHOLDS_PATH = config.ARTIFACTS_DIR / "auto_thresholds.json"

BETA = 0.5          # precision-leaning F_beta for rule quality
N_CANDIDATES = 14   # quantile candidates per predicate
Q_RANGE = (0.20, 0.97)


def _candidates(v: np.ndarray) -> np.ndarray:
    return np.unique(np.quantile(v, np.linspace(*Q_RANGE, N_CANDIDATES)))


def _fbeta(tp, fp, fn, beta=BETA):
    p = tp / np.maximum(tp + fp, 1)
    r = tp / np.maximum(tp + fn, 1)
    b2 = beta * beta
    return (1 + b2) * p * r / np.maximum(b2 * p + r, 1e-9)


def calibrate(scores: pd.DataFrame, y_idx: np.ndarray, calib_mask: np.ndarray,
              classes: list[str] | None = None) -> dict:
    """Per-class thresholds maximizing rule F_beta on the calibration rows."""
    classes = classes or config.STEREO_CLASSES
    thr = {}
    W = scores["woman_present"].to_numpy()[calib_mask]
    for c in classes:
        C = scores[f"{c}_context"].to_numpy()[calib_mask]
        S = scores[f"{c}_stereotype"].to_numpy()[calib_mask]
        T = scores[f"{c}_text_stereotype"].to_numpy()[calib_mask]
        is_c = (y_idx[calib_mask] == config.LABEL_TO_IDX[c])
        n_pos = int(is_c.sum())

        cw, cc, cs, ct = _candidates(W), _candidates(C), _candidates(S), _candidates(T)
        # indicator matrices (n_cand, N) + all stereotype-OR pairs (ns*nt, N)
        Wg, Cg = W[None, :] > cw[:, None], C[None, :] > cc[:, None]
        Sg, Tg = S[None, :] > cs[:, None], T[None, :] > ct[:, None]
        OR = (Sg[:, None, :] | Tg[None, :, :]).reshape(-1, len(W))

        best = (-1.0, None)
        for i in range(len(cw)):
            for j in range(len(cc)):
                base = Wg[i] & Cg[j]
                fired = OR & base[None, :]                       # (ns*nt, N)
                tp = (fired & is_c[None, :]).sum(1)
                fp = fired.sum(1) - tp
                fb = _fbeta(tp, fp, n_pos - tp)
                k = int(fb.argmax())
                if fb[k] > best[0]:
                    best = (float(fb[k]),
                            {"woman_present": float(cw[i]), "context": float(cc[j]),
                             "stereotype": float(cs[k // len(ct)]),
                             "text_stereotype": float(ct[k % len(ct)])})
        thr[c] = best[1]
    return thr


def evaluate(scores: pd.DataFrame, thr: dict, classes: list[str] | None = None) -> pd.DataFrame:
    """rules.evaluate()-compatible frame under per-class thresholds (vectorized)."""
    classes = classes or config.STEREO_CLASSES
    N = len(scores)
    W = scores["woman_present"].to_numpy()
    out = {}
    fired_all = np.zeros((N, len(classes)), bool)
    trig_all = np.zeros((N, len(classes)), np.float32)
    for j, c in enumerate(classes):
        t = thr[c]
        fired = ((W > t["woman_present"])
                 & (scores[f"{c}_context"].to_numpy() > t["context"])
                 & ((scores[f"{c}_stereotype"].to_numpy() > t["stereotype"])
                    | (scores[f"{c}_text_stereotype"].to_numpy() > t["text_stereotype"])))
        trig = np.maximum(scores[f"{c}_stereotype"].to_numpy(),
                          scores[f"{c}_text_stereotype"].to_numpy()).astype(np.float32)
        fired_all[:, j], trig_all[:, j] = fired, trig
        out[f"{c}_fired"], out[f"{c}_trigger"] = fired, trig

    any_f = fired_all.any(1)
    masked = np.where(fired_all, trig_all, -np.inf)
    best_j = masked.argmax(1)
    idx_of = np.array([config.LABEL_TO_IDX[c] for c in classes])
    out["sym_pred"] = np.where(any_f, idx_of[best_j], -1)
    out["sym_conf"] = np.where(any_f, trig_all[np.arange(N), best_j], 0.0)
    out["fired_rules"] = [
        [RULE_OF_CLASS[c] for j, c in enumerate(classes) if fired_all[i, j]]
        + ([META_RULE] if any_f[i] else [])
        for i in range(N)
    ]
    return pd.DataFrame(out, index=scores.index)


def save(thr: dict) -> None:
    AUTO_THRESHOLDS_PATH.write_text(json.dumps(thr, indent=1), encoding="utf-8")


def load() -> dict:
    return json.loads(AUTO_THRESHOLDS_PATH.read_text(encoding="utf-8"))


def main():
    from nesy.data import dataset as ds
    from nesy.symbolic import grounding, predicate_gen, rules

    emb = ds.load_embeddings()
    y = emb.labels
    calib = emb.df["split"].isin(["train", "val"]).to_numpy()
    te = emb.split_mask("test")

    for tag, protos in (("hand vocabulary", grounding.build_prototypes()),
                        ("auto vocabulary", predicate_gen.build_prototypes(
                            predicate_gen.generate_prompts(), save=False))):
        scores = grounding.compute_scores(emb, protos)
        thr = calibrate(scores, y, calib)
        rd = evaluate(scores, thr)
        cov = float(np.array([rd[f"{c}_fired"] for c in config.STEREO_CLASSES]).any(0)[te].mean())
        prec = rules.rule_precision(rd.loc[te], y[te])
        print(f"\n=== {tag}: per-class auto-calibrated thresholds ===")
        for c in config.STEREO_CLASSES:
            t = thr[c]
            print(f"  {c:<11} woman>{t['woman_present']:.3f} ctx>{t['context']:.3f} "
                  f"stereo>{t['stereotype']:.3f} text>{t['text_stereotype']:.3f} "
                  f"| test precision={prec[c]:.3f}")
        print(f"  coverage (test, outcome not target) = {cov:.3f}")


if __name__ == "__main__":
    main()

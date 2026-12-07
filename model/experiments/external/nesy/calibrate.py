"""
Calibrate the four symbolic thresholds to our CLIP's cosine scale.

The paper's literal thresholds (0.55-0.70) were tuned for a different CLIP
build and do not transfer (our image-text cosines sit ~0.2, text-text ~0.8).
Since the original code is lost, we recover thresholds by matching the paper's
*reported rule statistics* (Table VI): rule coverage ~= 0.333, while keeping the
concrete-stereotype (Kitchen) rule precise (Table VII). Selection uses the
train+val split only (thresholds are fixed hyper-parameters); test is reported.

Writes artifacts/thresholds.json.

Run:  python -m tests.threshold_calibration
"""
from __future__ import annotations

import json

import numpy as np

from nesy import config
from nesy.data import dataset as ds
from nesy.symbolic import grounding

CLASSES = config.STEREO_CLASSES
TARGET_COVERAGE = 0.333


def _firing(scores, thr: dict):
    """Per-class boolean fire matrix (N, 4) given a threshold dict."""
    W = scores["woman_present"].to_numpy()
    fires = []
    for c in CLASSES:
        ctx = scores[f"{c}_context"].to_numpy()
        st = scores[f"{c}_stereotype"].to_numpy()
        tx = scores[f"{c}_text_stereotype"].to_numpy()
        fired = (W > thr["woman_present"]) & (ctx > thr["context"]) & (
            (st > thr["stereotype"]) | (tx > thr["text_stereotype"])
        )
        fires.append(fired)
    return np.stack(fires, axis=1)  # (N, 4)


def rule_stats(scores, y, thr: dict) -> dict:
    fire = _firing(scores, thr)              # (N,4)
    any_fired = fire.any(axis=1)
    coverage = float(any_fired.mean())
    n_subtype = fire.sum(axis=1)
    n_total = n_subtype + any_fired.astype(int)   # + R5 when any subtype fires
    avg_fired = float(n_total.mean())
    avg_fired_given = float(n_total[any_fired].mean()) if any_fired.any() else 0.0

    align, prec = {}, {}
    for j, c in enumerate(CLASSES):
        ci = config.LABEL_TO_IDX[c]
        f = fire[:, j]
        tp = int(((y == ci) & f).sum())
        align[c] = tp / max(int((y == ci).sum()), 1)
        prec[c] = tp / max(int(f.sum()), 1)
    return dict(coverage=coverage, avg_fired=avg_fired, avg_fired_given=avg_fired_given,
                alignment=align, precision=prec)


def search(scores, y) -> dict:
    grid = {
        "woman_present": np.arange(0.17, 0.241, 0.01),
        "context": np.arange(0.18, 0.261, 0.01),
        "stereotype": np.arange(0.22, 0.311, 0.01),
        "text_stereotype": np.arange(0.74, 0.861, 0.02),
    }
    best, best_key = None, None
    for tw in grid["woman_present"]:
        for tc in grid["context"]:
            for ts in grid["stereotype"]:
                for tt in grid["text_stereotype"]:
                    thr = {"woman_present": float(tw), "context": float(tc),
                           "stereotype": float(ts), "text_stereotype": float(tt)}
                    s = rule_stats(scores, y, thr)
                    if not (0.30 <= s["coverage"] <= 0.36):
                        continue
                    # prefer coverage near target, then precise Kitchen + mean precision
                    mean_prec = np.mean([s["precision"][c] for c in CLASSES])
                    key = (
                        -abs(s["coverage"] - TARGET_COVERAGE) * 5.0
                        + s["precision"]["kitchen"]
                        + 0.5 * mean_prec
                    )
                    if best is None or key > best_key:
                        best, best_key, best["thr"] = s, key, thr  # type: ignore
                        best = {**s, "thr": thr}
    return best


def main():
    emb = ds.load_embeddings()
    scores = grounding.compute_scores(emb)
    cal = emb.df["split"].isin(["train", "val"]).to_numpy()
    test = (emb.df["split"] == "test").to_numpy()
    y = emb.df["label_idx"].to_numpy()

    best = search(scores[cal].reset_index(drop=True), y[cal])
    thr = best["thr"]
    config.THRESHOLDS_PATH.write_text(json.dumps(thr, indent=2), encoding="utf-8")
    print("[calib] selected thresholds:", json.dumps(thr))
    print(f"[calib] (calibration split) coverage={best['coverage']:.3f}  "
          f"avg_fired={best['avg_fired']:.2f}  avg_fired|fired={best['avg_fired_given']:.2f}")

    s = rule_stats(scores[test].reset_index(drop=True), y[test], thr)
    print("\n=== Table VI (TEST): rule coverage & firing ===")
    print(f"  Rule coverage (any rule fires) : {s['coverage']:.3f}   (paper 0.333)")
    print(f"  Avg. fired rules / sample      : {s['avg_fired']:.2f}    (paper 0.93)")
    print(f"  Avg. fired rules | fired       : {s['avg_fired_given']:.2f}    (paper 2.79)")
    print("\n=== Table VII (TEST): alignment & precision ===")
    paper = {"kitchen": (0.574, 0.861), "leadership": (0.225, 0.281),
             "working": (0.104, 0.071), "shopping": (0.200, 0.120)}
    print(f"  {'Rule':<22}{'Align':>7}{'Prec':>7}   (paper Align/Prec)")
    for c in CLASSES:
        pa, pp = paper[c]
        print(f"  R-{c:<19}{s['alignment'][c]:>7.3f}{s['precision'][c]:>7.3f}   ({pa:.3f}/{pp:.3f})")


if __name__ == "__main__":
    main()

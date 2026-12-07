"""Emotion gold-label cache.

Aligns the emotion gold labels (dataset/emotion_labels.json) to the manifest
row order as a 6-d vector [sarcasm, contempt, anger, humor, neutral,
gender_directed]. The annotation file covers every manifest row; a missing
entry is an error.

Gold is used only to train the emotion head and as an upper bound -- never at
inference (the deployed pipeline uses the emotion head's predictions).

Run:  python -m nesy.emotion.gold
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from nesy import config
from nesy.data import dataset as ds


def _manifest_keys(df: pd.DataFrame) -> list[str]:
    """Manifest path -> dataset-relative key (matches emotion_labels.json keys)."""
    return df["path"].str.replace(r"^dataset/", "", regex=True).tolist()


def load_gold(df: pd.DataFrame | None = None) -> np.ndarray:
    """Return gold (N,6) float32 aligned to manifest order."""
    if df is None:
        df = ds.load_manifest()
    em = json.loads(config.EMOTION_LABELS_JSON.read_text(encoding="utf-8"))

    names = config.EMOTION_NAMES
    gold = np.zeros((len(df), config.EMOTION_DIM), dtype=np.float32)
    missing = []

    for i, key in enumerate(_manifest_keys(df)):
        e = em.get(key)
        if not e or "emotions" not in e or "error" in e:
            missing.append(key)
            continue
        emo = e["emotions"]
        gold[i, :5] = [float(emo.get(n, 0)) for n in names]
        gold[i, 5] = 1.0 if e.get("gender_directed") else 0.0

    if missing:
        raise KeyError(
            f"{len(missing)} manifest rows missing from {config.EMOTION_LABELS_JSON.name} "
            f"(e.g. {missing[0]}); the annotation file must cover every row."
        )
    return gold


def build_cache() -> None:
    df = ds.load_manifest()
    gold = load_gold(df)
    np.save(config.EMOTION_GOLD_PATH, gold)
    print(f"[emotion-gold] saved {config.EMOTION_GOLD_PATH.name} {gold.shape} "
          f"({len(df)} rows, all annotated)")


if __name__ == "__main__":
    build_cache()

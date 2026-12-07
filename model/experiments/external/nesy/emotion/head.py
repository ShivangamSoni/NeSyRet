"""Emotion head (inference-only).

Trains a small head on the frozen CLIP fused embedding [v; u_ocr] (1024) to
reproduce the 6-d emotion gold labels: 5 tone intensities (regressed to [0,1]
via sigmoid, MSE) + gender_directed (BCE), trained on the training split.

To avoid leakage when the emotion-head outputs are later fed into the neural
classifier (a stacked model), TRAIN-split predictions are produced out-of-fold
(K-fold); val/test rows are predicted by a head trained on all train rows.
Caches:
  * emotion_outputs.npy (N,6) in [0,1]  -> neural 6-d source + policy state
  * emotion_hidden.npy  (N,512)         -> hidden representation

Reports gold-vs-predicted fidelity on the held-out test split (the key
question: can frozen CLIP reconstruct the emotion gold labels?).

Run:  python -m nesy.emotion.head
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.model_selection import KFold, cross_val_score
from torch.utils.data import DataLoader, TensorDataset

from nesy import config
from nesy.base import set_seed
from nesy.data import dataset as ds
from nesy.emotion.gold import load_gold

_device = "cuda" if torch.cuda.is_available() else "cpu"


class EmotionHead(nn.Module):
    def __init__(self, in_dim: int, hidden: int, n_tones: int = 5, dropout: float = 0.3):
        super().__init__()
        self.backbone = nn.Sequential(nn.Linear(in_dim, hidden), nn.ReLU(), nn.Dropout(dropout))
        self.tone = nn.Linear(hidden, n_tones)
        self.gd = nn.Linear(hidden, 1)

    def forward(self, x):
        h = self.backbone(x)
        return h, torch.sigmoid(self.tone(h)), torch.sigmoid(self.gd(h))


def _train_head(X, tone_t, gd_t, idx, cfg) -> EmotionHead:
    set_seed(config.SEED)
    model = EmotionHead(X.shape[1], cfg["hidden"], dropout=cfg["dropout"]).to(_device)
    opt = torch.optim.Adam(model.parameters(), lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    mse, bce = nn.MSELoss(), nn.BCELoss()
    loader = DataLoader(
        TensorDataset(torch.from_numpy(X[idx]), torch.from_numpy(tone_t[idx]),
                      torch.from_numpy(gd_t[idx])),
        batch_size=cfg["batch_size"], shuffle=True,
    )
    model.train()
    for _ in range(cfg["epochs"]):
        for xb, tb, gb in loader:
            xb, tb, gb = xb.to(_device), tb.to(_device), gb.to(_device)
            opt.zero_grad()
            _, tone, gd = model(xb)
            loss = mse(tone, tb) + bce(gd.squeeze(1), gb)
            loss.backward()
            opt.step()
    return model


@torch.no_grad()
def _predict(model, X) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    h, tone, gd = model(torch.from_numpy(X).to(_device))
    out6 = torch.cat([tone, gd], dim=1)
    return h.cpu().numpy().astype(np.float32), out6.cpu().numpy().astype(np.float32)


def load_outputs() -> tuple[np.ndarray, np.ndarray]:
    return np.load(config.EMOTION_OUTPUTS_PATH), np.load(config.EMOTION_HIDDEN_PATH)


def fit_head(emb=None, cfg=None) -> EmotionHead:
    """Train the final emotion head on all train rows (for live inference)."""
    cfg = cfg or config.EMOTION_HEAD
    if emb is None:
        emb = ds.load_embeddings()
    gold = load_gold(emb.df)
    X = emb.features("both").astype(np.float32)
    tone_t = (gold[:, :5] / 2.0).astype(np.float32)
    gd_t = gold[:, 5].astype(np.float32)
    tr = np.where((emb.df["split"] == "train").to_numpy())[0]
    return _train_head(X, tone_t, gd_t, tr, cfg)


def predict_emotion(model: EmotionHead, vu: np.ndarray) -> np.ndarray:
    """frozen CLIP [v;u] (N,1024) -> 6-d emotion outputs in [0,1]."""
    _, out6 = _predict(model, vu.astype(np.float32))
    return out6


def build_cache() -> None:
    cfg = config.EMOTION_HEAD
    emb = ds.load_embeddings()
    gold = load_gold(emb.df)
    X = emb.features("both").astype(np.float32)            # [v; u_ocr]
    tone_t = (gold[:, :5] / 2.0).astype(np.float32)        # 0-2 -> [0,1]
    gd_t = gold[:, 5].astype(np.float32)

    df = emb.df
    train = (df["split"] == "train").to_numpy()
    test = (df["split"] == "test").to_numpy()
    tr = np.where(train)[0]
    print(f"[emotion-head] training on {len(tr)} train rows ({_device}); "
          f"OOF {cfg['n_folds']}-fold for train, final head for the rest")

    H = np.zeros((len(df), cfg["hidden"]), np.float32)
    O = np.zeros((len(df), config.EMOTION_DIM), np.float32)

    # out-of-fold predictions for train rows
    kf = KFold(cfg["n_folds"], shuffle=True, random_state=config.SEED)
    oof = np.zeros(len(df), bool)
    for a, b in kf.split(tr):
        m = _train_head(X, tone_t, gd_t, tr[a], cfg)
        h, o = _predict(m, X[tr[b]])
        H[tr[b]], O[tr[b]], oof[tr[b]] = h, o, True

    # final head (trained on all train rows) predicts everything else
    final = _train_head(X, tone_t, gd_t, tr, cfg)
    rest = np.where(~oof)[0]
    h, o = _predict(final, X[rest])
    H[rest], O[rest] = h, o

    np.save(config.EMOTION_OUTPUTS_PATH, O)
    np.save(config.EMOTION_HIDDEN_PATH, H)
    print(f"[emotion-head] saved outputs {O.shape} + hidden {H.shape}")

    _fidelity_report(O, gold, test, df)


def _fidelity_report(O, gold, test, df) -> None:
    tl = np.where(test)[0]
    print(f"\n=== Gold vs emotion-head fidelity (held-out test, n={len(tl)}) ===")
    pred_tone = O[tl, :5] * 2.0
    print(f"  {'tone':<10}{'Pearson r':>10}{'MAE(0-2)':>10}")
    for i, name in enumerate(config.EMOTION_NAMES):
        r = float(np.corrcoef(pred_tone[:, i], gold[tl, i])[0, 1])
        mae = float(np.abs(pred_tone[:, i] - gold[tl, i]).mean())
        print(f"  {name:<10}{r:>10.3f}{mae:>10.3f}")
    auc = roc_auc_score(gold[tl, 5], O[tl, 5])
    f1 = f1_score(gold[tl, 5], O[tl, 5] > 0.5)
    print(f"  gender_directed: ROC-AUC={auc:.3f}  F1@0.5={f1:.3f}")

    # how much class signal the 6-d emotion carries on its own
    y = df["label"].astype(str).to_numpy()
    yb = (y != "non_stereotype").astype(int)
    lr = LogisticRegression(max_iter=2000, class_weight="balanced")
    f1_pred5 = cross_val_score(lr, O, y, cv=5, scoring="f1_macro").mean()
    f1_gold5 = cross_val_score(lr, gold, y, cv=5, scoring="f1_macro").mean()
    f1_predb = cross_val_score(lr, O, yb, cv=5, scoring="f1_macro").mean()
    f1_goldb = cross_val_score(lr, gold, yb, cv=5, scoring="f1_macro").mean()
    print("\n  Emotion-only signal (5-fold CV macro-F1):")
    print(f"    5-class : head={f1_pred5:.3f}  gold={f1_gold5:.3f}")
    print(f"    binary  : head={f1_predb:.3f}  gold={f1_goldb:.3f}")


if __name__ == "__main__":
    build_cache()

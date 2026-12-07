"""A fine-tuned CLIP backbone (E3.1) behind the frozen encoders' interface.

E3.3 asks whether the symbolic layer still adds anything on top of the STRONGEST
neural path. Answering it means rebuilding the whole symbolic pipeline -- concept
bank, thresholds, DNF rules, decision layer -- inside the *fine-tuned* embedding
space, which encoder_scaling.py already knows how to do for any object exposing
encode_images / encode_texts. This module is that object.

Grounding the mined phrases matters as much as the image side: a concept centroid
is the mean of phrase and image vectors, so the phrases must be embedded by the
same tuned text tower or the two halves live in different spaces.

Note for interpreting E3.3: the tuned encoder saw train+val labels, so its
trainval embeddings are more separable than its test embeddings. Rules induced on
trainval therefore start from an optimistic view of the feature space. Test rows
are untouched by training, so nothing leaks -- but the symbolic layer's headroom
on top of a fine-tuned encoder is measured under a handicap the frozen rows do
not carry, and the honest reading is a lower bound on what it adds.

  set_model("ft-l14"); encode_texts([...]); encode_images([...])
"""
from __future__ import annotations

import numpy as np
import torch

from nesy.neural import ft_clip as ftc

_model = _proc = None
_key = None
_device = "cuda" if torch.cuda.is_available() else "cpu"


def set_model(key: str) -> None:
    """Load the fine-tuned backbone for `key` ("ft-l14" / "l14"); cached per key."""
    global _model, _proc, _key
    k = key[3:] if key.startswith("ft-") else key
    if _key == k and _model is not None:
        return
    _model, _proc, hp = ftc.load_ft(k, device=_device)
    _key = k
    print(f"  [ft-enc] loaded fine-tuned CLIP {k} ({hp['mode']}, text={hp['text']})", flush=True)


def _need():
    if _model is None:
        raise RuntimeError("call set_model(<key>) first")
    return _model, _proc


def embed_dim(key: str) -> int:
    set_model(key)
    return _model.clip.config.projection_dim


@torch.no_grad()
def encode_texts(texts: list[str], batch_size: int = 256) -> np.ndarray:
    model, proc = _need()
    ids, am = ftc.tokens(proc, texts)
    out = []
    for i in range(0, len(texts), batch_size):
        with torch.autocast(_device, dtype=torch.bfloat16, enabled=_device == "cuda"):
            u = model.clip.get_text_features(input_ids=ids[i : i + batch_size].to(_device),
                                             attention_mask=am[i : i + batch_size].to(_device)
                                             ).pooler_output.float()
        out.append((u / u.norm(dim=-1, keepdim=True)).cpu().numpy())
    return np.concatenate(out).astype(np.float32)


@torch.no_grad()
def encode_images(paths: list[str], batch_size: int = 32) -> np.ndarray:
    model, proc = _need()
    mean, std = ftc.norm_stats(proc, _device)
    out = []
    for i in range(0, len(paths), batch_size):
        px = ftc.load_px(paths[i : i + batch_size])
        x = torch.from_numpy(px).to(_device).float().div_(255)
        with torch.autocast(_device, dtype=torch.bfloat16, enabled=_device == "cuda"):
            v = model.clip.get_image_features(pixel_values=(x - mean) / std).pooler_output.float()
        out.append((v / v.norm(dim=-1, keepdim=True)).cpu().numpy())
    return np.concatenate(out).astype(np.float32)

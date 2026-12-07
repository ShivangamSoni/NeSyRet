"""Frozen CLIP ViT-L/14 embeddings of images and texts, and the per-collection cache.

The cache for a collection is one npz with `ids`, `v` (image), `u_text`, `u_text_norm` (the
watermark-normalised transcription, the field every predicate reads) and `u_caption`; all
L2-normalised float32, projected pooler outputs of the HF CLIPModel.
"""
import json
import os
import time

import numpy as np

from . import config

_model = _proc = None
_device = None


def get_clip(device=None):
    global _model, _proc, _device
    if _model is None:
        import torch
        from transformers import CLIPModel, CLIPProcessor
        _device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        _model = CLIPModel.from_pretrained(config.CLIP_MODEL).to(_device).eval()
        for p in _model.parameters():
            p.requires_grad_(False)
        _proc = CLIPProcessor.from_pretrained(config.CLIP_MODEL)
    return _model, _proc, _device


def encode_texts(texts, batch=256, device=None):
    import torch
    model, proc, dev = get_clip(device); out = []
    with torch.no_grad():
        for i in range(0, len(texts), batch):
            chunk = [t if isinstance(t, str) and t else "" for t in texts[i:i + batch]]
            inp = proc(text=chunk, return_tensors="pt", padding=True, truncation=True).to(dev)
            emb = model.get_text_features(**inp); emb = emb.pooler_output if hasattr(emb, "pooler_output") else emb
            out.append((emb / emb.norm(dim=-1, keepdim=True)).float().cpu().numpy())
    return np.concatenate(out, 0).astype(np.float32)


def open_rgb(path):
    from PIL import Image
    p = str(path)
    if os.name == "nt" and len(p) >= 255 and not p.startswith("\\\\?\\"):
        p = "\\\\?\\" + p
    return Image.open(p).convert("RGB")


def encode_images(paths, batch=64, device=None, log=print):
    import torch
    from PIL import Image
    model, proc, dev = get_clip(device); out = []; t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(paths), batch):
            imgs = []
            for p in paths[i:i + batch]:
                try:
                    imgs.append(open_rgb(p))
                except Exception as e:
                    log(f"  [warn] cannot open {p}: {e}; grey placeholder"); imgs.append(Image.new("RGB", (224, 224), (127, 127, 127)))
            inp = proc(images=imgs, return_tensors="pt").to(dev)
            emb = model.get_image_features(**inp); emb = emb.pooler_output if hasattr(emb, "pooler_output") else emb
            out.append((emb / emb.norm(dim=-1, keepdim=True)).float().cpu().numpy())
            if (i // batch) % 20 == 0:
                log(f"  images {i + len(imgs)}/{len(paths)}  {(i + len(imgs)) / max(1e-6, time.time() - t0):.1f} img/s")
    return np.concatenate(out, 0).astype(np.float32)


def build_cache(rows, captions, out_path, device=None, log=print):
    """rows: records with id, path, text, text_norm; captions: {id: caption}. Writes the npz and a sidecar json."""
    ids = [r["id"] for r in rows]
    arrays = {"ids": np.array(ids), "v": encode_images([r["path"] for r in rows], device=device, log=log),
              "u_text": encode_texts([r.get("text", "") for r in rows], device=device),
              "u_text_norm": encode_texts([r.get("text_norm", "") for r in rows], device=device)}
    if all(i in captions for i in ids):
        arrays["u_caption"] = encode_texts([captions[i] for i in ids], device=device)
    else:
        log(f"  [note] captions cover {sum(i in captions for i in ids)}/{len(ids)} ids; u_caption not written")
    os.makedirs(os.path.dirname(out_path), exist_ok=True); np.savez(out_path, **arrays)
    json.dump({"model": config.CLIP_MODEL, "n": len(ids), "arrays": {k: list(v.shape) for k, v in arrays.items()}, "built": time.strftime("%Y-%m-%d %H:%M")},
              open(out_path[:-4] + ".json", "w"), indent=1)
    log(f"[clip] wrote {out_path} " + str({k: list(v.shape) for k, v in arrays.items()}))

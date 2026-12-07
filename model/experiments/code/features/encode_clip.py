"""CLIP embeddings for a collection: image, each text field, and the caption.

    python code/features/encode_clip.py mami_test [--model openai/clip-vit-large-patch14] [--limit 8 --device cpu]

Writes features/<model-tag>/<collection>.npz with
    ids        (N,) str, e.g. "test/15236.jpg"
    v          (N, D) float32, L2-normalised image embeddings
    u_<field>  (N, D) one array per text field of the collection
    u_caption  (N, D) if features/captions/<collection>.jsonl covers every id
and a sidecar .json with the model name, dtype, counts and timestamp.

Same recipe as the nesy encoder (HF CLIPModel, projected pooler output,
L2-normalised), so the concept bank code can consume these arrays unchanged.
CLIP truncates text at 77 tokens; long transcriptions lose their tail.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections_ as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FEATURES = os.path.join(ROOT, "features")
DEFAULT_MODEL = "openai/clip-vit-large-patch14"


def tag_for(model):
    return model.split("/")[-1].replace("clip-vit-", "clip-").replace("-patch", "-p")


def load_captions(collection):
    p = os.path.join(FEATURES, "captions", f"{collection}.jsonl")
    if not os.path.isfile(p):
        return {}
    return {json.loads(l)["id"]: json.loads(l)["caption"] for l in open(p, encoding="utf-8") if l.strip()}


@torch.no_grad()
def encode_texts(model, proc, texts, device, dtype, batch=256):
    out = []
    for i in range(0, len(texts), batch):
        chunk = [t if isinstance(t, str) and t else "" for t in texts[i:i + batch]]
        inp = proc(text=chunk, return_tensors="pt", padding=True, truncation=True).to(device)
        emb = model.get_text_features(**inp)
        emb = emb.pooler_output if hasattr(emb, "pooler_output") else emb
        emb = emb / emb.norm(dim=-1, keepdim=True)
        out.append(emb.float().cpu().numpy())
    return np.concatenate(out, 0).astype(np.float32)


@torch.no_grad()
def encode_images(model, proc, paths, device, dtype, batch=64):
    out = []
    t0 = time.time()
    for i in range(0, len(paths), batch):
        imgs = []
        for p in paths[i:i + batch]:
            try:
                imgs.append(C.open_image(p))
            except Exception as e:
                print(f"  [warn] cannot open {p}: {e}; grey placeholder", flush=True)
                imgs.append(Image.new("RGB", (224, 224), (127, 127, 127)))
        inp = proc(images=imgs, return_tensors="pt").to(device)
        if dtype == torch.float16:
            inp["pixel_values"] = inp["pixel_values"].half()
        emb = model.get_image_features(**inp)
        emb = emb.pooler_output if hasattr(emb, "pooler_output") else emb
        emb = emb / emb.norm(dim=-1, keepdim=True)
        out.append(emb.float().cpu().numpy())
        if (i // batch) % 20 == 0:
            print(f"  images {i + len(imgs)}/{len(paths)}  {(i + len(imgs)) / max(1e-6, time.time() - t0):.1f} img/s", flush=True)
    return np.concatenate(out, 0).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", choices=C.COLLECTIONS)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()

    from transformers import CLIPModel, CLIPProcessor
    out_dir = a.out_dir or os.path.join(FEATURES, tag_for(a.model))
    os.makedirs(out_dir, exist_ok=True)
    rows = C.load(a.collection)
    if a.limit:
        rows = rows[: a.limit]
    ids = [r["id"] for r in rows]
    dtype = torch.float16 if a.device.startswith("cuda") else torch.float32
    model = CLIPModel.from_pretrained(a.model, torch_dtype=dtype).to(a.device).eval()
    proc = CLIPProcessor.from_pretrained(a.model)
    print(f"[clip] {a.collection}: {len(rows)} rows, model {a.model}, device {a.device}", flush=True)

    t0 = time.time()
    arrays = {"ids": np.array(ids)}
    arrays["v"] = encode_images(model, proc, [r["path"] for r in rows], a.device, dtype)
    for f in C.text_fields(a.collection):
        arrays[f"u_{f}"] = encode_texts(model, proc, [r[f] for r in rows], a.device, dtype)
    caps = load_captions(a.collection)
    have = [i for i in ids if i in caps]
    if len(have) == len(ids):
        arrays["u_caption"] = encode_texts(model, proc, [caps[i] for i in ids], a.device, dtype)
    else:
        print(f"  [note] captions cover {len(have)}/{len(ids)} ids; u_caption not written", flush=True)

    out = os.path.join(out_dir, f"{a.collection}.npz")
    np.savez(out, **arrays)
    meta = {"model": a.model, "dtype": str(dtype), "n": len(ids), "arrays": {k: list(v.shape) for k, v in arrays.items()},
            "collection": a.collection, "seconds": round(time.time() - t0, 1), "ts": time.time(),
            "captions_included": "u_caption" in arrays}
    json.dump(meta, open(os.path.join(out_dir, f"{a.collection}.json"), "w"), indent=1)
    print(f"[clip] wrote {out} {meta['arrays']} in {meta['seconds']}s", flush=True)


if __name__ == "__main__":
    main()

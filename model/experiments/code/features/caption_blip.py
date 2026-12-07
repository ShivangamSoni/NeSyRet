"""BLIP-large captions for every image in a collection. Resumable.

    python code/features/caption_blip.py mami_test [--limit 8 --device cpu]

Writes features/captions/<collection>.jsonl, one line per image:
    {"id": ..., "caption": ..., "model": ..., "ts": ...}
Existing lines are kept and their ids skipped, so an interrupted run resumes.

The captioner is deliberately a plain image captioner, not a VLM: the caption
field must describe the picture, not judge it, because every system reads it.
"""
import argparse
import json
import os
import sys
import time

import torch
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections_ as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, "features", "captions")
MODEL = "Salesforce/blip-image-captioning-large"
PREFIX = "a picture of"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", choices=C.COLLECTIONS)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--batch", type=int, default=24)
    ap.add_argument("--max-new-tokens", type=int, default=40)
    ap.add_argument("--beams", type=int, default=3)
    ap.add_argument("--out-dir", default=OUT_DIR)
    a = ap.parse_args()

    from transformers import BlipForConditionalGeneration, BlipProcessor
    os.makedirs(a.out_dir, exist_ok=True)
    out_path = os.path.join(a.out_dir, f"{a.collection}.jsonl")
    done = set()
    if os.path.isfile(out_path):
        done = {json.loads(l)["id"] for l in open(out_path, encoding="utf-8") if l.strip()}

    rows = C.load(a.collection)
    if a.limit:
        rows = rows[: a.limit]
    todo = [r for r in rows if r["id"] not in done]
    print(f"[caption] {a.collection}: {len(rows)} images, {len(done)} done, {len(todo)} to do, "
          f"device {a.device}", flush=True)
    if not todo:
        return

    dtype = torch.float16 if a.device.startswith("cuda") else torch.float32
    proc = BlipProcessor.from_pretrained(MODEL)
    model = BlipForConditionalGeneration.from_pretrained(MODEL, torch_dtype=dtype).to(a.device).eval()

    t0 = time.time()
    with open(out_path, "a", encoding="utf-8") as fh, torch.no_grad():
        for i in range(0, len(todo), a.batch):
            chunk = todo[i:i + a.batch]
            imgs = []
            for r in chunk:
                try:
                    imgs.append(C.open_image(r["path"]))
                except Exception as e:
                    print(f"  [warn] cannot open {r['id']}: {e}; grey placeholder", flush=True)
                    imgs.append(Image.new("RGB", (384, 384), (127, 127, 127)))
            # conditional captioning: the prefix steers BLIP toward describing the scene
            # rather than transcribing the overlaid text, which the transcription field already holds
            inp = proc(images=imgs, text=[PREFIX] * len(imgs), return_tensors="pt").to(a.device, dtype)
            gen = model.generate(**inp, max_new_tokens=a.max_new_tokens, num_beams=a.beams,
                                 no_repeat_ngram_size=3, repetition_penalty=1.3)
            caps = proc.batch_decode(gen, skip_special_tokens=True)
            ts = time.time()
            for r, cap in zip(chunk, caps):
                cap = cap.strip()
                if cap.lower().startswith(PREFIX):
                    cap = cap[len(PREFIX):].strip()
                fh.write(json.dumps({"id": r["id"], "caption": cap, "model": MODEL,
                                     "ts": ts}, ensure_ascii=False) + "\n")
            fh.flush()
            n = i + len(chunk)
            if (i // a.batch) % 10 == 0:
                rate = n / max(1e-6, time.time() - t0)
                print(f"  {n}/{len(todo)}  {rate:.1f} img/s", flush=True)
    print(f"[caption] done {a.collection} in {time.time() - t0:.0f}s -> {out_path}", flush=True)


if __name__ == "__main__":
    main()

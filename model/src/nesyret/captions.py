"""BLIP-large captions, one per image, resumable. The captioner is a plain image captioner, not a
vision-language model: the caption must describe the picture, not judge it, because every
system in the comparison reads it."""
import json
import os
import time

from . import config

PREFIX = "a picture of"


def caption(rows, out_path, device=None, batch=24, max_new_tokens=40, beams=3, log=print):
    """rows: records with id and path. Appends {id, caption, model} lines; ids already present are skipped."""
    import torch
    from PIL import Image
    from transformers import BlipForConditionalGeneration, BlipProcessor
    from .clip import open_rgb
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    done = {json.loads(l)["id"] for l in open(out_path, encoding="utf-8")} if os.path.isfile(out_path) else set()
    todo = [r for r in rows if r["id"] not in done]
    log(f"[caption] {len(rows)} images, {len(done)} done, {len(todo)} to do")
    if not todo:
        return
    device = device or ("cuda" if torch.cuda.is_available() else "cpu"); dtype = torch.float16 if device.startswith("cuda") else torch.float32
    proc = BlipProcessor.from_pretrained(config.BLIP_MODEL)
    model = BlipForConditionalGeneration.from_pretrained(config.BLIP_MODEL, torch_dtype=dtype).to(device).eval()
    t0 = time.time()
    with open(out_path, "a", encoding="utf-8") as fh, torch.no_grad():
        for i in range(0, len(todo), batch):
            chunk = todo[i:i + batch]; imgs = []
            for r in chunk:
                try:
                    imgs.append(open_rgb(r["path"]))
                except Exception as e:
                    log(f"  [warn] cannot open {r['id']}: {e}; grey placeholder"); imgs.append(Image.new("RGB", (384, 384), (127, 127, 127)))
            inp = proc(images=imgs, text=[PREFIX] * len(imgs), return_tensors="pt").to(device, dtype)
            gen = model.generate(**inp, max_new_tokens=max_new_tokens, num_beams=beams, no_repeat_ngram_size=3, repetition_penalty=1.3)
            for r, cap in zip(chunk, proc.batch_decode(gen, skip_special_tokens=True)):
                cap = cap.strip(); cap = cap[len(PREFIX):].strip() if cap.lower().startswith(PREFIX) else cap
                fh.write(json.dumps({"id": r["id"], "caption": cap, "model": config.BLIP_MODEL}, ensure_ascii=False) + "\n")
            fh.flush()
            if (i // batch) % 10 == 0:
                log(f"  {i + len(chunk)}/{len(todo)}  {(i + len(chunk)) / max(1e-6, time.time() - t0):.1f} img/s")
    log(f"[caption] done in {time.time() - t0:.0f}s -> {out_path}")

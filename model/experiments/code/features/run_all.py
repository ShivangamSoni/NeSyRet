"""Build every feature cache, in order, idempotently.

    python code/features/run_all.py            # captions for all three, then CLIP L/14 with captions
    python code/features/run_all.py --skip-captions

Each step is a subprocess so a crash in one is logged and the next still runs.
Output goes to features/build.log and features/README.md.
"""
import argparse
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
FEATURES = os.path.join(ROOT, "features")
LOG = os.path.join(FEATURES, "build.log")
COLLECTIONS = ["mami_test", "wbms", "mami_train"]      # smallest first, so problems surface early
CLIP = "openai/clip-vit-large-patch14"
PY = sys.executable


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def run(args):
    log("RUN " + " ".join(args))
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    with open(LOG, "a", encoding="utf-8") as fh:
        rc = subprocess.call([PY] + args, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, env=env)
    log(f"EXIT {rc}")
    return rc


def caption_complete(c):
    p = os.path.join(FEATURES, "captions", f"{c}.jsonl")
    if not os.path.isfile(p):
        return 0
    return sum(1 for l in open(p, encoding="utf-8") if l.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-captions", action="store_true")
    ap.add_argument("--collections", default=",".join(COLLECTIONS))
    a = ap.parse_args()
    cols = a.collections.split(",")
    os.makedirs(FEATURES, exist_ok=True)
    log(f"=== feature build start: {cols} ===")
    sys.path.insert(0, HERE)
    import collections_ as C
    sizes = {c: len(C.load(c)) for c in cols}
    log(f"collection sizes {sizes}")

    if not a.skip_captions:
        for c in cols:
            if caption_complete(c) >= sizes[c]:
                log(f"captions {c}: complete, skipping")
                continue
            run([os.path.join(HERE, "caption_blip.py"), c])
    for c in cols:
        run([os.path.join(HERE, "encode_clip.py"), c, "--model", CLIP])

    # summary
    lines = ["# features/", "", f"Built {time.strftime('%Y-%m-%d %H:%M')} by `code/features/run_all.py`.", "",
             "| Collection | Rows | Captions | CLIP file | Arrays |", "|---|---|---|---|---|"]
    for c in cols:
        meta_p = os.path.join(FEATURES, "clip-large-p14", f"{c}.json")
        meta = json.load(open(meta_p)) if os.path.isfile(meta_p) else {}
        lines.append(f"| {c} | {sizes[c]} | {caption_complete(c)} | {'yes' if meta else 'missing'} | "
                     f"{meta.get('arrays', '')} |")
    lines += ["", f"Captioner: Salesforce/blip-image-captioning-large, beams 3, max 40 new tokens. "
              f"Encoder: {CLIP}, fp16 on GPU, L2-normalised projected embeddings, text truncated at 77 tokens.",
              "Ids are `split/file_name` (MAMI) and `wbms/<manifest id>`. Regenerate with the same script; never edit by hand."]
    open(os.path.join(FEATURES, "README.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    log("=== feature build end ===")


if __name__ == "__main__":
    main()

"""VLM-grounded predicates: one query-independent call per meme returning binary attributes.

    python code/vlm_predicates/extract.py test [--limit 100] [--workers 6]
    python code/vlm_predicates/extract.py tuning|induction|wbms|exist ...

The VLM (Gemma 4 31B IT via the API, temperature 0, thinking MINIMAL) describes the meme
against the fixed attribute list in attributes.json; it is asked to describe, not to judge
harm. Output: results/raw/vlm_attr_<model>_<collection>.jsonl with {id, file_name, status,
attrs: {A01: 0/1, ...}, raw, latency_s, usage}. Resumable. Rules are induced over these
attributes by code/vlm_predicates/induce.py; the explanation of a retrieval then names
attributes a person can check against the meme.
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "code", "baselines"), os.path.join(ROOT, "code", "features")):
    sys.path.insert(0, p)
from gemma_api import Runner, MODEL  # noqa: E402

ATTR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "attributes.json"), encoding="utf-8"))
IDS = list(ATTR["attributes"])
PROMPT = ("You are describing an internet meme for a content analyst who will search a collection by attributes. "
          "The image is attached; its text reads:\n\"{text}\"\n\n"
          "For each attribute below answer 1 if it applies to this meme (from the image, the text, or both) and 0 if it does not. "
          "Describe what the meme shows and says; do not judge whether it is harmful. Be literal: an attribute applies only if the meme actually contains it.\n\n"
          + "\n".join(f"{k}: {v}" for k, v in ATTR["attributes"].items())
          + "\n\nAnswer with only a JSON object mapping every attribute id to 0 or 1, like {{\"A01\": 1, \"A02\": 0, ...}}.")


def load_collection(name):
    if name in ("tuning", "induction"):
        rows = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "train_sample.jsonl"), encoding="utf-8")]
        rows = [r for r in rows if r["half"] == name]
        for r in rows:
            r["path"] = os.path.join(ROOT, "external", "dataset", "MAMI", "TRAINING", r["file_name"])
        return rows
    if name == "test":
        rows = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8")]
        for r in rows:
            r["id"] = f"test/{r['file_name']}"; r["path"] = os.path.join(ROOT, "external", "dataset", "MAMI", "test", r["file_name"])
        return rows
    import collections_ as C
    rows = C.load(name)
    for r in rows:
        r["file_name"] = os.path.basename(r["path"]); r["text"] = r.get("text_ocr_norm") if name == "wbms" else r["text_norm"]
    return rows


def parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except Exception:
        return None
    out = {}
    for k in IDS:
        if k not in d:
            return None
        try:
            out[k] = 1 if int(d[k]) else 0
        except Exception:
            return None
    return out


class AttrRunner(Runner):
    def call(self, row, nudge=False):
        img = open(row["path"], "rb").read()
        mime = "image/png" if row["file_name"].lower().endswith(".png") else "image/jpeg"
        text = PROMPT.format(text=row.get("text", "")) + ("\nReturn only the JSON object." if nudge else "")
        return self.client.models.generate_content(model=self.model, contents=[self.types.Part.from_bytes(data=img, mime_type=mime), text], config=self._config())

    def one(self, row):
        rec = {"id": row["id"], "file_name": row["file_name"], "model": self.model, "attr_version": ATTR["version"], "status": "error",
               "attrs": None, "raw": None, "latency_s": None, "usage": None, "error": None, "ts": None}
        t0 = time.time(); attempt = -1; net_waits = 0
        while attempt < 5:
            attempt += 1
            try:
                resp = self.call(row, nudge=(attempt >= 1 and rec["status"] == "parse_error"))
            except Exception as e:
                msg = str(e)
                if any(k in msg for k in ("getaddrinfo", "Server disconnected", "Connection reset", "ConnectError", "timed out")):
                    net_waits += 1; rec["error"] = msg[:800]
                    if net_waits > 30:
                        break
                    time.sleep(60); attempt -= 1; continue
                if "thinking" in msg.lower():
                    self.use_thinking_off = False; continue
                if any(k in msg for k in ("429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE", "500", "DEADLINE")):
                    time.sleep(min(90, 2 ** attempt * 5)); rec["error"] = msg[:800]; continue
                rec["error"] = msg[:800]; break
            try:
                text = resp.text
            except Exception:
                text = None
            rec["raw"] = text
            try:
                um = resp.usage_metadata; rec["usage"] = {"prompt": getattr(um, "prompt_token_count", None), "output": getattr(um, "candidates_token_count", None)}
            except Exception:
                pass
            at = parse(text)
            if at:
                rec.update(status="ok", attrs=at, error=None); break
            rec["status"] = "parse_error"; rec["error"] = "attribute JSON incomplete"
            if attempt >= 1:
                break
        rec["latency_s"] = round(time.time() - t0, 2); rec["ts"] = time.time()
        return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", choices=["test", "tuning", "induction", "wbms", "exist"])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--model", default=MODEL)
    a = ap.parse_args()
    out = os.path.join(ROOT, "results", "raw", f"vlm_attr_{a.model}_{a.collection}.jsonl")
    done = set()
    if os.path.isfile(out):
        done = {json.loads(l)["id"] for l in open(out, encoding="utf-8") if l.strip() and json.loads(l)["status"] == "ok"}
    rows = load_collection(a.collection)
    if a.limit:
        rows = rows[: a.limit]
    todo = [r for r in rows if r["id"] not in done]
    print(f"[attr] {a.model} {a.collection}: {len(rows)} memes, {len(done)} done, {len(todo)} to do, {len(IDS)} attributes, workers {a.workers}", flush=True)
    runner = AttrRunner(a.model, PROMPT, a.workers)
    t0 = time.time(); n = n_ok = 0
    with open(out, "a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=a.workers) as ex:
        for f in as_completed([ex.submit(runner.one, r) for r in todo]):
            rec = f.result(); n += 1; n_ok += rec["status"] == "ok"
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
            if n % 25 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} ok {n_ok}  {n / (time.time() - t0) * 60:.1f} memes/min  elapsed {(time.time() - t0) / 60:.1f} min", flush=True)
    print(f"[attr] done -> {out}", flush=True)


if __name__ == "__main__":
    main()

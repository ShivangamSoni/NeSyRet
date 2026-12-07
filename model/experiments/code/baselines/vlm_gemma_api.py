"""B8c: Gemma 4 31B IT through the Google AI API as a pointwise VLM ranker with the B8 prompt
(image + text + the twelve query definitions -> a 0-100 score per query). Same prompt and
temperature as the local Qwen3-VL run, so the two rows differ only in the model. Resumable.

    python code/baselines/vlm_gemma_api.py test [--workers 3] [--limit 5]

Output: results/raw/vlm_gemma-4-31b-it_test.jsonl. Uses the API client of code/baselines/gemma_api.py
(key, safety and thinking settings).
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "code", "baselines"),):
    sys.path.insert(0, p)
from gemma_api import Runner, MODEL  # noqa: E402
from vlm_rerank import PROMPT, parse, load_collection  # noqa: E402


class B8Runner(Runner):
    def call(self, row, nudge=False):
        img = open(row["path"], "rb").read()
        mime = "image/png" if row["file_name"].lower().endswith(".png") else "image/jpeg"
        text = PROMPT.format(text=row["text"]) + ("\nReturn only the JSON object." if nudge else "")
        contents = [self.types.Part.from_bytes(data=img, mime_type=mime), text]
        return self.client.models.generate_content(model=self.model, contents=contents, config=self._config())

    def one(self, row):
        rec = {"id": row["id"], "file_name": row["file_name"], "model": self.model, "status": "error", "scores": None,
               "raw": None, "latency_s": None, "usage": None, "error": None, "ts": None}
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
                um = resp.usage_metadata
                rec["usage"] = {"prompt": getattr(um, "prompt_token_count", None), "output": getattr(um, "candidates_token_count", None)}
            except Exception:
                pass
            sc = parse(text)
            if sc:
                rec.update(status="ok", scores=sc, error=None); break
            rec["status"] = "parse_error"; rec["error"] = "no 12-key JSON"
            if attempt >= 1:
                break
        rec["latency_s"] = round(time.time() - t0, 2); rec["ts"] = time.time()
        return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", choices=["test", "tuning"])
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--model", default=MODEL)
    a = ap.parse_args()
    out = os.path.join(ROOT, "results", "raw", f"vlm_{a.model}_{a.collection}.jsonl")
    done = set()
    if os.path.isfile(out):
        done = {json.loads(l)["id"] for l in open(out, encoding="utf-8") if l.strip() and json.loads(l)["status"] == "ok"}
    rows = load_collection(a.collection)
    if a.limit:
        rows = rows[: a.limit]
    todo = [r for r in rows if r["id"] not in done]
    print(f"[b8c] {a.model} {a.collection}: {len(rows)} memes, {len(done)} done, {len(todo)} to do, workers {a.workers}", flush=True)
    runner = B8Runner(a.model, PROMPT, a.workers)
    t0 = time.time(); n = n_ok = 0
    with open(out, "a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(runner.one, r) for r in todo]
        for f in as_completed(futs):
            rec = f.result(); n += 1; n_ok += rec["status"] == "ok"
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
            if n % 25 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} ok {n_ok}  {n / (time.time() - t0) * 60:.1f} memes/min  elapsed {(time.time() - t0) / 60:.1f} min", flush=True)
    print(f"[b8c] done -> {out}", flush=True)


if __name__ == "__main__":
    main()

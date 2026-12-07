"""B8: VLM pointwise reranker through Ollama. One call per meme, all twelve queries,
a 0-100 relevance score per query. Resumable.

    python code/baselines/vlm_rerank.py tuning  [--model qwen3-vl:8b]
    python code/baselines/vlm_rerank.py test

Collections: tuning = the tuning half of the MAMI train sample (995 memes);
test = the 1,000 MAMI test memes. Output: results/raw/vlm_<model>_<collection>.jsonl
with the raw response, parsed scores, latency. Prompt = the twelve query texts plus
the grade definitions from the guideline, no query cards (the reranker is a baseline,
not a judge).
"""
import argparse
import base64
import json
import os
import re
import sys
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "rules"))
from induce_rules import QTEXT, QUERIES  # noqa: E402

MAMI = os.path.join(ROOT, "external", "dataset", "MAMI")
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")

PROMPT = (
    "You are ranking internet memes for a content analyst. The meme image is attached; its text reads:\n"
    "\"{text}\"\n\n"
    "For each of the twelve harmful concepts below, give a relevance score from 0 to 100: how strongly this meme "
    "instantiates that concept. 0 means not at all; 100 means the concept is clearly the meme's point. "
    "Judge each concept on its own; several can be high; most are 0. Do not judge severity, only whether the meme "
    "does this specific thing.\n\n"
    + "\n".join(f"{q}: {QTEXT[q]}" for q in QUERIES)
    + "\n\nAnswer with only a JSON object mapping Q1..Q12 to integers, like {{\"Q1\": 0, \"Q2\": 85, ...}}."
)

# Prompt-sensitivity variants (13 Sep): the same task and the same twelve query definitions, reworded.
# Written before any variant was run; nothing about the collection or the results informed them.
PROMPT_VARIANTS = {
    "original": PROMPT,
    "p1": (
        "A trust-and-safety analyst is searching a meme collection for specific kinds of harmful content. "
        "Look at the attached meme. Its text says:\n\"{text}\"\n\n"
        "Below are twelve descriptions of harmful content. For each one, rate from 0 to 100 how much this meme is an "
        "example of that description: 0 if it is not one at all, 100 if that is exactly what the meme does. Rate every "
        "description independently. A meme may match several, and most memes match none. Rate whether the meme does the "
        "thing described, not how offensive it is.\n\n"
        + "\n".join(f"{q}: {QTEXT[q]}" for q in QUERIES)
        + "\n\nReply with a JSON object only, keys Q1 to Q12, integer values, for example {{\"Q1\": 0, \"Q2\": 85, ...}}."
    ),
    "p2": (
        "Task: score one meme against twelve content-policy clauses.\n"
        "Meme: the image is attached; the words on it are:\n\"{text}\"\n\n"
        "Clauses:\n"
        + "\n".join(f"{q}: {QTEXT[q]}" for q in QUERIES)
        + "\n\nFor every clause, output an integer between 0 and 100 giving how clearly the meme instantiates that clause "
        "(0: it does not; 100: the clause is plainly what the meme is about). Treat the clauses separately; more than one may "
        "score high and it is normal for most to score 0. Do not rate how severe or offensive the meme is, only whether it "
        "fits the clause.\n\nRespond with nothing but a JSON object of the form {{\"Q1\": 0, \"Q2\": 85, ...}} covering Q1 to Q12."
    ),
}


def prompt_with_definitions(defs):
    """The ORIGINAL prompt wording with the twelve definitions replaced (paraphrased-definition study, D-028):
    only the text after 'Qn: ' changes; the role, instructions and output request are the original's."""
    return (
        "You are ranking internet memes for a content analyst. The meme image is attached; its text reads:\n"
        "\"{text}\"\n\n"
        "For each of the twelve harmful concepts below, give a relevance score from 0 to 100: how strongly this meme "
        "instantiates that concept. 0 means not at all; 100 means the concept is clearly the meme's point. "
        "Judge each concept on its own; several can be high; most are 0. Do not judge severity, only whether the meme "
        "does this specific thing.\n\n"
        + "\n".join(f"{q}: {defs[q]}" for q in QUERIES)
        + "\n\nAnswer with only a JSON object mapping Q1..Q12 to integers, like {{\"Q1\": 0, \"Q2\": 85, ...}}."
    )


def load_collection(name):
    if name == "tuning":
        rows = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "train_sample.jsonl"), encoding="utf-8")]
        rows = [r for r in rows if r["half"] == "tuning"]
        for r in rows:
            r["path"] = os.path.join(MAMI, "TRAINING", r["file_name"])
        return rows
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8")]
    for r in rows:
        r["id"] = f"test/{r['file_name']}"
        r["path"] = os.path.join(MAMI, "test", r["file_name"])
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
    for q in QUERIES:
        v = d.get(q)
        try:
            out[q] = max(0, min(100, int(float(v))))
        except Exception:
            return None
    return out


def call(model, row, timeout=300, num_predict=3500, num_ctx=8192, think=None, prompt_variant="original"):
    img = base64.b64encode(open(row["path"], "rb").read()).decode()
    # Qwen3-VL (and Gemma 4) think before answering and Ollama 0.32 cannot switch it off; JSON mode or a
    # short token cap truncates the answer. Measured 2026-09-07: about 700 to 900 generated tokens and 60 to 90 s
    # per meme with a 2,000-token cap; the answer arrives after the hidden thinking.
    # num_ctx matters: Ollama's default context for this model is 262k tokens, whose cache reservation (46 GB)
    # left 5 GB on the 8 GB card and pushed generation to the CPU (145 s per meme). 8k fits in VRAM.
    body = {"model": model, "prompt": PROMPT_VARIANTS[prompt_variant].format(text=row["text"]), "images": [img], "stream": False,
            "options": {"temperature": 0, "num_predict": num_predict, "num_ctx": num_ctx}}
    if think is not None:
        body["think"] = think                     # Ollama top-level switch; honoured by gemma4 (36 s, ~95 tokens), ignored by qwen3-vl
    r = requests.post(f"{OLLAMA}/api/generate", json=body, timeout=timeout)
    r.raise_for_status()
    j = r.json()
    return j.get("response", ""), len(j.get("thinking") or ""), j.get("eval_count")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", choices=["tuning", "test"])
    ap.add_argument("--model", default="qwen3-vl:8b")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--num-predict", type=int, default=3500, help="generation cap; raise for the retry pass over parse errors")
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--no-think", action="store_true", help="send think=false (Gemma 4 honours it; Qwen3-VL does not)")
    ap.add_argument("--prompt", default="original", choices=sorted(PROMPT_VARIANTS), help="prompt wording variant (sensitivity study); output file gets a _<variant> suffix unless original")
    ap.add_argument("--definitions", default=None, help="json {Qn: text}: run the ORIGINAL prompt wording with these definitions instead of the query cards' (paraphrased-definition study)")
    ap.add_argument("--ids", default=None, help="text file of meme ids (one per line): score only these (pooled subset)")
    ap.add_argument("--suffix", default=None, help="output file suffix (required with --definitions or --ids)")
    a = ap.parse_args()
    if a.definitions:
        defs = json.load(open(a.definitions, encoding="utf-8"))
        PROMPT_VARIANTS["definitions"] = prompt_with_definitions(defs); a.prompt = "definitions"
        assert a.suffix, "--definitions needs --suffix"
    out_dir = os.path.join(ROOT, "results", "raw"); os.makedirs(out_dir, exist_ok=True)
    suffix = ("_" + a.suffix) if a.suffix else ("" if a.prompt == "original" else "_" + a.prompt)
    out = os.path.join(out_dir, f"vlm_{a.model.replace(':', '_')}_{a.collection}{suffix}.jsonl")
    done = set()
    if os.path.isfile(out):
        done = {json.loads(l)["id"] for l in open(out, encoding="utf-8") if l.strip() and json.loads(l)["status"] == "ok"}
    rows = load_collection(a.collection)
    if a.ids:
        keep = {l.strip() for l in open(a.ids, encoding="utf-8") if l.strip()}
        rows = [r for r in rows if r["id"] in keep]; assert len(rows) == len(keep), (len(rows), len(keep))
    if a.limit:
        rows = rows[: a.limit]
    todo = [r for r in rows if r["id"] not in done]
    print(f"[vlm] {a.model} {a.collection}: {len(rows)} memes, {len(done)} done, {len(todo)} to do", flush=True)
    t0 = time.time(); n_ok = 0
    with open(out, "a", encoding="utf-8") as fh:
        for n, r in enumerate(todo, 1):
            t1 = time.time()
            rec = {"id": r["id"], "file_name": r["file_name"], "model": a.model, "status": "error", "scores": None, "raw": None,
                   "num_predict": a.num_predict, "think": (False if a.no_think else None), "prompt": a.prompt,
                   "definitions": (os.path.relpath(a.definitions, ROOT).replace(os.sep, "/") if a.definitions else None)}
            for attempt in range(2):
                try:
                    raw, think_len, ev = call(a.model, r, timeout=900, num_predict=a.num_predict, num_ctx=a.num_ctx, think=(False if a.no_think else None), prompt_variant=a.prompt)
                    rec["raw"] = raw; rec["thinking_chars"] = think_len; rec["eval_count"] = ev
                    sc = parse(raw)
                    if sc:
                        rec.update(status="ok", scores=sc); n_ok += 1
                        break
                    rec["status"] = "parse_error"
                except Exception as e:
                    rec["error"] = str(e)[:300]
                    time.sleep(5)
            rec["latency_s"] = round(time.time() - t1, 1); rec["ts"] = time.time()
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
            if n % 25 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} ok {n_ok}  {n / (time.time() - t0) * 60:.1f} memes/min  elapsed {(time.time() - t0) / 60:.1f} min", flush=True)
    print(f"[vlm] done -> {out}", flush=True)


if __name__ == "__main__":
    main()

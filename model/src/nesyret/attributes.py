"""The attribute layer: a vision-language model answers fifty descriptive yes/no questions about a
meme, once, without seeing any clause. The questions (artifacts/attributes.json) were written
from the clause cards; the model is told to describe, not to judge harm.

Two backends: a local Ollama server (config.OLLAMA_MODEL, thinking off) and the model
provider's API (config.API_MODEL, thinking minimal, needs GOOGLE_API_KEY). The reported model's
attributes came from the API backend. Output lines: {id, file_name, model, status, attrs, raw}.
"""
import base64
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

from . import config


def load_attribute_list(path=None):
    return json.load(open(path or os.path.join(config.ARTIFACTS, "attributes.json"), encoding="utf-8"))["attributes"]


def prompt_for(text, attributes):
    return ("You are describing an internet meme for a content analyst who will search a collection by attributes. "
            "The image is attached; its text reads:\n\"" + text + "\"\n\n"
            "For each attribute below answer 1 if it applies to this meme (from the image, the text, or both) and 0 if it does not. "
            "Describe what the meme shows and says; do not judge whether it is harmful. Be literal: an attribute applies only if the meme actually contains it.\n\n"
            + "\n".join(f"{k}: {v}" for k, v in attributes.items())
            + "\n\nAnswer with only a JSON object mapping every attribute id to 0 or 1, like {\"A01\": 1, \"A02\": 0, ...}.")


def parse(text, ids):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except Exception:
        return None
    out = {}
    for k in ids:
        if k not in d:
            return None
        try:
            out[k] = 1 if int(d[k]) else 0
        except Exception:
            return None
    return out


def call_ollama(path, text, attributes, model=config.OLLAMA_MODEL, timeout=900):
    import requests
    img = base64.b64encode(open(path, "rb").read()).decode()
    body = {"model": model, "prompt": prompt_for(text, attributes), "images": [img], "stream": False, "think": False,
            "options": {"temperature": 0, "num_predict": 1500, "num_ctx": 8192}}
    r = requests.post(f"{config.OLLAMA_URL}/api/generate", json=body, timeout=timeout); r.raise_for_status()
    return r.json().get("response", "")


class _Api:
    def __init__(self, model=config.API_MODEL):
        from google import genai
        from google.genai import types
        key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        if not key:
            raise SystemExit("GOOGLE_API_KEY (or GEMINI_API_KEY) is not set")
        self.client, self.types, self.model = genai.Client(api_key=key), types, model
        self.safety = [types.SafetySetting(category=c, threshold="BLOCK_NONE") for c in (
            "HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH", "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")]

    def __call__(self, path, text, attributes):
        img = open(path, "rb").read(); mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
        cfg = self.types.GenerateContentConfig(temperature=0.0, max_output_tokens=4096, safety_settings=self.safety,
                                               thinking_config=self.types.ThinkingConfig(thinking_level="MINIMAL"))
        resp = self.client.models.generate_content(model=self.model, contents=[self.types.Part.from_bytes(data=img, mime_type=mime), prompt_for(text, attributes)], config=cfg)
        return resp.text


def describe(path, text, attributes, backend="ollama"):
    """One meme -> {A01: 0/1, ...} or None when the model's answer could not be parsed."""
    caller = call_ollama if backend == "ollama" else _Api()
    raw = caller(path, text, attributes); at = parse(raw, list(attributes))
    if at is None:
        raw = caller(path, text + "\nReturn only the JSON object.", attributes); at = parse(raw, list(attributes))
    return at, raw


def extract(rows, out_path, attributes, backend="ollama", workers=1, log=print):
    """rows: records with id, file_name, path, text_norm. Appends one line per meme; done ids are skipped."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    done = set()
    if os.path.isfile(out_path):
        done = {json.loads(l)["id"] for l in open(out_path, encoding="utf-8") if l.strip() and json.loads(l)["status"] == "ok"}
    todo = [r for r in rows if r["id"] not in done]
    model = config.OLLAMA_MODEL if backend == "ollama" else config.API_MODEL
    log(f"[attr] {backend} {model}: {len(rows)} memes, {len(done)} done, {len(todo)} to do, {len(attributes)} attributes")
    caller = call_ollama if backend == "ollama" else _Api()

    def one(r):
        rec = {"id": r["id"], "file_name": r["file_name"], "model": model, "status": "error", "attrs": None, "raw": None, "error": None}
        t0 = time.time()
        for attempt in range(3):
            try:
                raw = caller(r["path"], r.get("text_norm", "") + ("\nReturn only the JSON object." if attempt else ""), attributes)
            except Exception as e:
                rec["error"] = str(e)[:500]; time.sleep(min(60, 5 * 2 ** attempt)); continue
            rec["raw"] = raw; at = parse(raw, list(attributes))
            if at:
                rec.update(status="ok", attrs=at, error=None); break
            rec.update(status="parse_error", error="attribute JSON incomplete")
        rec["latency_s"] = round(time.time() - t0, 1); return rec

    t0 = time.time(); n = ok = 0
    with open(out_path, "a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=workers) as ex:
        for f in as_completed([ex.submit(one, r) for r in todo]):
            rec = f.result(); n += 1; ok += rec["status"] == "ok"
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
            if n % 25 == 0 or n == len(todo):
                log(f"  {n}/{len(todo)} ok {ok}  {(time.time() - t0) / max(n, 1):.0f} s per meme")
    log(f"[attr] done -> {out_path}")


def attr_frame(ids, attrs_by_id, attributes):
    """Binary attribute columns, named 'concept:\"attr:A01 <first 40 characters of the question>\"'; a meme without a record has 0."""
    keys = list(attributes)
    X = np.array([[attrs_by_id[i][k] if i in attrs_by_id else 0 for k in keys] for i in ids], np.float32)
    return pd.DataFrame(X, columns=[f'concept:"attr:{k} {attributes[k][:40]}"' for k in keys])

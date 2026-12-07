"""Client for Gemma 4 31B through the Google AI API: the key, the safety settings and the thinking setting.

Subclasses add the prompt, the call and the parsing of one meme: the pointwise ranker of
code/baselines/vlm_gemma_api.py and the attribute extractor of code/vlm_predicates/extract.py.
"""
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL = "gemma-4-31b-it"


def load_env_key():
    key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    envp = os.path.join(ROOT, ".env")
    for line in open(envp, encoding="utf-8"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            if k.strip() in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
                return v.strip().strip('"').strip("'")
    sys.exit("no GOOGLE_API_KEY / GEMINI_API_KEY in environment or .env")


class Runner:
    def __init__(self, model, prompt, workers):
        from google import genai
        from google.genai import types
        self.genai, self.types = genai, types
        self.client = genai.Client(api_key=load_env_key())
        self.model = model
        self.prompt = prompt
        self.prompt_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        self.workers = workers
        self.safety = [types.SafetySetting(category=c, threshold="BLOCK_NONE") for c in (
            "HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH",
            "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")]
        self.use_safety = True
        self.use_thinking_off = True

    def _config(self, nudge=False):
        kw = dict(temperature=0.0, max_output_tokens=4096)
        if self.use_safety:
            kw["safety_settings"] = self.safety
        if self.use_thinking_off:
            # Gemma 4 spends a hidden thinking budget per call (about 1,600 tokens in the dry run),
            # which slowed calls to 30-60 s and pushed one past the output cap. thinking_budget=0 and
            # thinking_level=LOW are rejected for this model; MINIMAL is accepted and removes the cost
            # (11.8 s, total tokens = prompt + answer, measured 2026-09-06).
            kw["thinking_config"] = self.types.ThinkingConfig(thinking_level="MINIMAL")
        return self.types.GenerateContentConfig(**kw)

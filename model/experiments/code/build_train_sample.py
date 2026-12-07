"""The 2,000-meme MAMI training sample (induction and tuning halves).

    python code/build_train_sample.py

Stratified 50/50 misogynous, seeded, excluding the five train memes whose
transcription appears verbatim in the test set (notes/data_check.md). Split
1,000 / 1,000 into an induction half (per-query rule induction) and a tuning
half (K, tau, alpha, choice of neural retriever). Written to
benchmark/train_sample.jsonl with a `half` field.
"""
import json
import os
import random

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAMI = os.path.join(ROOT, "external", "dataset", "MAMI")
OUT = os.path.join(ROOT, "benchmark", "train_sample.jsonl")
SEED = 20260908
N_PER_HALF = 1000


def main():
    tr = pd.read_csv(os.path.join(MAMI, "TRAINING", "training.csv"), sep="\t", encoding="utf-8-sig")
    te = pd.read_csv(os.path.join(MAMI, "test", "Test.csv"), sep="\t")
    test_texts = {str(t).strip().lower() for t in te["Text Transcription"].fillna("")}
    tr["t"] = tr["Text Transcription"].fillna("").astype(str)
    dup = tr[tr.t.str.strip().str.lower().isin(test_texts)]
    print(f"excluding {len(dup)} train memes with a transcription verbatim in test: {dup.file_name.tolist()}")
    tr = tr[~tr.index.isin(dup.index)]
    rng = random.Random(SEED)
    rows = []
    for mis in (1, 0):
        pool = tr[tr.misogynous == mis].file_name.tolist()
        rng.shuffle(pool)
        chosen = pool[:N_PER_HALF]          # 1,000 per class -> 2,000 total
        for i, fn in enumerate(chosen):
            r = tr[tr.file_name == fn].iloc[0]
            rows.append({"id": f"train/{fn}", "file_name": fn, "half": "induction" if i < N_PER_HALF // 2 else "tuning",
                         "text": r.t, "misogynous": int(r.misogynous), "shaming": int(r.shaming),
                         "stereotype": int(r.stereotype), "objectification": int(r.objectification),
                         "violence": int(r.violence)})
    rng.shuffle(rows)
    with open(OUT, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    c = pd.DataFrame(rows).groupby(["half", "misogynous"]).size()
    print(f"wrote {OUT}: {len(rows)} memes\n{c}")


if __name__ == "__main__":
    main()

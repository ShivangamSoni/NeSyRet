"""Build benchmark/pool.jsonl from the MAMI test set.

One line per test meme with its transcription and the five MAMI labels. The
judging app and the assignment builder read this file; nothing else does.

    python code/build_pool.py
"""
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAMI = os.path.join(ROOT, "external", "dataset", "MAMI")
OUT = os.path.join(ROOT, "benchmark", "pool.jsonl")


def main():
    tx = pd.read_csv(os.path.join(MAMI, "test", "Test.csv"), sep="\t")
    lb = pd.read_csv(os.path.join(MAMI, "test_labels.txt"), sep="\t", header=None,
                     names=["file_name", "misogynous", "shaming", "stereotype",
                            "objectification", "violence"])
    df = tx.merge(lb, on="file_name", how="inner")
    missing = [f for f in df.file_name if not os.path.isfile(os.path.join(MAMI, "test", f))]
    if missing:
        sys.exit(f"{len(missing)} images missing, e.g. {missing[:3]}")
    with open(OUT, "w", encoding="utf-8") as fh:
        for _, r in df.iterrows():
            fh.write(json.dumps({
                "split": "test",
                "file_name": r.file_name,
                "text": str(r["Text Transcription"]) if pd.notna(r["Text Transcription"]) else "",
                "misogynous": int(r.misogynous),
                "shaming": int(r.shaming),
                "stereotype": int(r.stereotype),
                "objectification": int(r.objectification),
                "violence": int(r.violence),
            }, ensure_ascii=False) + "\n")
    n_mis = int(df.misogynous.sum())
    print(f"wrote {OUT}: {len(df)} memes, {n_mis} misogynous")


if __name__ == "__main__":
    main()

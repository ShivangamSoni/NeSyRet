"""Restore the MAMI transcriptions in benchmark/pool.jsonl, train_pool.jsonl and train_sample.jsonl.

The release ships these files without the `text` field because the transcriptions belong to the
MAMI distribution (SemEval-2022 Task 5), which is obtained from its authors under its own terms.
Put the distribution under external/dataset/MAMI/ (TRAINING/training.csv, test/Test.csv) and run

    python code/attach_text.py

Rows are matched on file_name within the split; the field is added in place.
"""
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAMI = os.path.join(ROOT, "external", "dataset", "MAMI")


def transcriptions(path):
    df = pd.read_csv(path, sep="\t", encoding="utf-8-sig")
    col = next(c for c in df.columns if "transcription" in c.lower())
    return dict(zip(df["file_name"].astype(str), df[col].fillna("").astype(str)))


def main():
    text = {"train": transcriptions(os.path.join(MAMI, "TRAINING", "training.csv")),
            "test": transcriptions(os.path.join(MAMI, "test", "Test.csv"))}
    for fn in ("pool.jsonl", "train_pool.jsonl", "train_sample.jsonl"):
        p = os.path.join(ROOT, "benchmark", fn)
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        missing = 0
        for r in rows:
            t = text[r["split"]].get(r["file_name"])
            if t is None:
                missing += 1
            else:
                r["text"] = t
        with open(p, "w", encoding="utf-8", newline="\n") as out:
            for r in rows:
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{fn}: {len(rows)} rows, {missing} without a transcription")


if __name__ == "__main__":
    sys.exit(main())

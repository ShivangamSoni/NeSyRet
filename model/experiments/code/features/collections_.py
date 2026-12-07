"""The three document collections, as lists of records with stable ids.

    mami_test   1,000 memes: id "test/<file>", text = MAMI transcription
    mami_train  10,000 memes: id "train/<file>", text = MAMI transcription
    wbms        2,130 rows minus files missing on disk: id "wbms/<manifest id>",
                text_ocr (EasyOCR) and text_clean (human transcription from the filename)

Ids carry the split because five basenames repeat across MAMI train and test
(notes/data_check.md). Images are opened through the nesy long-path helper.
"""
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nesy = os.path.join(ROOT, "external")
MAMI = os.path.join(nesy, "dataset", "MAMI")
if nesy not in sys.path:
    sys.path.insert(0, nesy)

from nesy.data.imageio import open_rgb  # noqa: E402

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from textnorm import normalize  # noqa: E402

COLLECTIONS = ("mami_test", "mami_train", "wbms", "exist")


def mami_test():
    tx = pd.read_csv(os.path.join(MAMI, "test", "Test.csv"), sep="\t")
    lb = pd.read_csv(os.path.join(MAMI, "test_labels.txt"), sep="\t", header=None,
                     names=["file_name", "misogynous", "shaming", "stereotype",
                            "objectification", "violence"])
    df = tx.merge(lb, on="file_name", how="inner")
    return [{"id": f"test/{r.file_name}", "path": os.path.join(MAMI, "test", r.file_name),
             "text": _s(r["Text Transcription"]), "misogynous": int(r.misogynous),
             "shaming": int(r.shaming), "stereotype": int(r.stereotype),
             "objectification": int(r.objectification), "violence": int(r.violence)}
            for _, r in df.iterrows()]


def mami_train():
    df = pd.read_csv(os.path.join(MAMI, "TRAINING", "training.csv"), sep="\t", encoding="utf-8-sig")
    return [{"id": f"train/{r.file_name}", "path": os.path.join(MAMI, "TRAINING", r.file_name),
             "text": _s(r["Text Transcription"]), "misogynous": int(r.misogynous),
             "shaming": int(r.shaming), "stereotype": int(r.stereotype),
             "objectification": int(r.objectification), "violence": int(r.violence)}
            for _, r in df.iterrows()]


def wbms():
    man = pd.read_csv(os.path.join(nesy, "artifacts", "manifest.csv"), encoding="utf-8")
    w = man[man.source.astype(str).str.startswith("wbms")]
    out, missing = [], 0
    for _, r in w.iterrows():
        p = r.path if os.path.isabs(r.path) else os.path.join(nesy, r.path)
        if not os.path.isfile(p):
            missing += 1
            continue
        out.append({"id": f"wbms/{r.id}", "path": p, "text_ocr": _s(r.text_ocr),
                    "text_clean": _s(r.text_caption), "label": r.label,
                    "subsplit": r.subsplit, "kbs_split": r.split})
    if missing:
        print(f"[wbms] {missing} manifest rows have no image on disk; dropped", file=sys.stderr)
    return out


def exist():
    """EXIST 2024 memes, English training split (2,010 memes, six annotators each): id "exist/<id_EXIST>",
    text = the organisers' transcription, per-annotator task-6 category lists (ann_cats) and the task-4 YES count."""
    base = os.path.join(nesy, "dataset", "EXIST", "2024 EXIST", "EXIST 2024 Memes Dataset", "training")
    d = json.load(open(os.path.join(base, "EXIST2024_training.json"), encoding="utf-8"))
    out, missing = [], 0
    for k, v in d.items():
        if v["lang"] != "en":
            continue
        p = os.path.join(base, v["path_memes"])
        if not os.path.isfile(p):
            missing += 1
            continue
        ann = [[c for c in (a if isinstance(a, list) else [a]) if c and c != "-"] for a in v["labels_task6"]]
        out.append({"id": f"exist/{k}", "path": p, "text": _s(v["text"]).replace("�", " "),
                    "yes_votes": sum(1 for x in v["labels_task4"] if str(x).upper() == "YES"),
                    "n_annotators": len(v["labels_task4"]), "ann_cats": ann})
    if missing:
        print(f"[exist] {missing} rows have no image on disk; dropped", file=sys.stderr)
    return out


def load(name):
    rows = {"mami_test": mami_test, "mami_train": mami_train, "wbms": wbms, "exist": exist}[name]()
    for r in rows:                                   # normalised variants, decision D-018
        if name.startswith("mami") or name == "exist":
            r["text_norm"] = normalize(r["text"])
        else:
            r["text_ocr_norm"] = normalize(r["text_ocr"])
            r["text_clean_norm"] = normalize(r["text_clean"])
    return rows


def text_fields(name):
    """Which text fields to embed for a collection (raw and normalised)."""
    if name.startswith("mami") or name == "exist":
        return ("text", "text_norm")
    return ("text_ocr", "text_clean", "text_ocr_norm", "text_clean_norm")


def _s(x):
    return "" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x)


def open_image(path):
    return open_rgb(path)


if __name__ == "__main__":
    for c in COLLECTIONS:
        rows = load(c)
        print(c, len(rows), json.dumps(rows[0], ensure_ascii=False)[:160])

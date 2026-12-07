"""Build the MAMI-train concept bank(s) with the nesy procedure on CLIP L/14 features.

    python code/bank/build_bank.py [--ks 30,50,80]

Procedure (unchanged from nesy/symbolic/concept_layer.build):
  phrase anchors mined per class by smoothed log-odds  ->  CLIP text vectors
  + unsupervised caption-cluster anchors (k-means over train text embeddings)
  + unsupervised image-scene anchors (k-means over train image embeddings)
  -> per-modality gap correction -> k-means into K named concepts.

Two adaptations, both outside the nesy package:
  1. MAMI's sub-task B labels are multi-label. build_pool tests `label == class`,
     so each row's label is a MultiLabel object whose == means "contains". Mining
     classes: shaming, stereotype, objectification, violence, misogynous.
  2. config.CLIP_MODEL is set to openai/clip-vit-large-patch14 before the first
     encode, so mined phrases are embedded by the same encoder that produced
     features/clip-large-p14 (decision D-016).

Calibration rows: all 10,000 MAMI train memes. The test set never enters.

Outputs
  features/concept_bank/mami_l14_k<K>.npz/.json        the bank (centroids, gap centres, names)
  features/concept_bank/mami_l14_k<K>_phrases.json     mined phrases per class (documentation)
  features/concepts/mami_l14_k<K>/<collection>[_<field>].npz   concept-score frames: ids, names, scores
  features/concept_bank/README.md                      names and member mix per K
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nesy = os.path.join(ROOT, "external")
sys.path.insert(0, nesy)
sys.path.insert(0, os.path.join(ROOT, "code", "features"))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))

from nesy import config  # noqa: E402
config.CLIP_MODEL = "openai/clip-vit-large-patch14"      # must precede the first encode_texts call
from nesy.symbolic import concept_layer as cl  # noqa: E402
from nesy.symbolic import predicate_pool  # noqa: E402
from nesy.symbolic.predicate_gen import mine_class_phrases  # noqa: E402
import collections_ as C  # noqa: E402

FEAT = os.path.join(ROOT, "features", "clip-large-p14")
BANK_DIR = os.path.join(ROOT, "features", "concept_bank")
CONC_DIR = os.path.join(ROOT, "features", "concepts")
CLASSES = ["shaming", "stereotype", "objectification", "violence", "misogynous"]
# frame name suffix -> embedding array; normalised text everywhere (decision D-018)
TEXT_FIELDS = {"mami_test": {"": "u_text_norm"}, "mami_train": {"": "u_text_norm"},
               "wbms": {"_ocr": "u_text_ocr_norm", "_clean": "u_text_clean_norm"}}


class MultiLabel(frozenset):
    """A row label that compares equal to any class it contains, so the nesy
    single-label test `cal_labels == c` yields a correct per-class mask."""
    def __eq__(self, other):
        return other in self if isinstance(other, str) else frozenset.__eq__(self, other)

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = frozenset.__hash__


class Emb:
    def __init__(self, df, u, v):
        self.df, self.text_caption, self.image = df, u, v


QUERIES = [f"Q{i}" for i in range(1, 13)]


def induction_gold(exclude=()):
    """(id -> set of queries with a human grade >= 1) for the INDUCTION half: benchmark/judgments_train/ (blind rows,
    latest per pair; every planned pair not judged relevant, and every unplanned pair, carries no query label)."""
    halves = {json.loads(l)["id"]: json.loads(l)["half"]
              for l in open(os.path.join(ROOT, "benchmark", "train_sample.jsonl"), encoding="utf-8")}
    from qrels import train_labels_latest
    latest = train_labels_latest()
    out = {}
    for (i, q), g in latest.items():
        if g >= 1 and halves.get(i) == "induction" and q not in exclude:
            out.setdefault(i, set()).add(q)
    return out


def load_train(query_aligned=False, exclude=()):
    z = np.load(os.path.join(FEAT, "mami_train.npz"), allow_pickle=False)
    rows = C.load("mami_train")
    assert list(z["ids"]) == [r["id"] for r in rows], "feature cache and loader order differ"
    qlab = induction_gold(exclude) if query_aligned else {}
    caps = {}
    if query_aligned:
        caps = {json.loads(l)["id"]: json.loads(l)["caption"]
                for l in open(os.path.join(ROOT, "features", "captions", "mami_train.jsonl"), encoding="utf-8")}
    labels, texts = [], []
    for r in rows:
        s = {c for c in CLASSES[:4] if r[c] == 1}
        if r["misogynous"] == 1:
            s.add("misogynous")
        s |= qlab.get(r["id"], set())
        labels.append(MultiLabel(s))
        texts.append(r["text_norm"] + (" | " + caps[r["id"]] if query_aligned else ""))
    df = pd.DataFrame({"text_caption": texts, "label": labels})
    if query_aligned:
        print(f"[bank] query-aligned: {len(sil)} induction-half memes carry {labels} query labels ({sum(len(v) for v in sil.values())} pairs); "
              f"mining text = transcription | BLIP caption", flush=True)
    return Emb(df, z["u_text_norm"].astype(np.float32), z["v"].astype(np.float32)), rows


def split_scores(bank, u, v):
    """Text-side and image-side concept scores separately (the bank's score() keeps only the max)."""
    Uc = cl._unit(cl._unit(u) - bank.mu_t)
    Vc = cl._unit(cl._unit(v) - bank.mu_i)
    return (Uc @ bank.centroids.T).astype(np.float32), (Vc @ bank.centroids.T).astype(np.float32)


def frames_for(bank, tag):
    out_dir = os.path.join(CONC_DIR, tag)
    os.makedirs(out_dir, exist_ok=True)
    written = {}
    for coll, fields in TEXT_FIELDS.items():
        z = np.load(os.path.join(FEAT, f"{coll}.npz"), allow_pickle=False)
        for suffix, f in fields.items():
            u, v = z[f].astype(np.float32), z["v"].astype(np.float32)
            S = bank.score(u, v)
            St, Si = split_scores(bank, u, v)
            name = f"{coll}{suffix}"
            p = os.path.join(out_dir, f"{name}.npz")
            np.savez(p, ids=z["ids"], names=np.array(bank.names), scores=S, scores_txt=St, scores_img=Si)
            written[name] = S.shape
    return written


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ks", default="30,50,80")
    ap.add_argument("--seed", type=int, default=config.SEED)
    ap.add_argument("--query-aligned", action="store_true",
                    help="add the 12 queries as mining classes (human training judgments of the induction half) and BLIP captions to the mining text")
    ap.add_argument("--exclude-queries", default="", help="comma-separated queries left out of the mining classes (held-out clause experiment, P3)")
    ap.add_argument("--labels", choices=["gold"], default="gold", help="query mining labels for --query-aligned: the human training judgments (benchmark/qrels/qrels_train.jsonl)")
    ap.add_argument("--prefix", default="mami_l14", help="output tag prefix; frames go to features/concepts/<prefix>_k<K>")
    ap.add_argument("--lex", type=int, default=cl.LEX_RICH, help="mined phrases per class")
    a = ap.parse_args()
    ks = [int(k) for k in a.ks.split(",")]
    os.makedirs(BANK_DIR, exist_ok=True)

    excl = tuple(q for q in a.exclude_queries.split(",") if q)
    emb, rows = load_train(query_aligned=a.query_aligned, exclude=excl)
    trainval = np.ones(len(rows), bool)
    classes = CLASSES + ([q for q in QUERIES if q not in excl] if a.query_aligned else [])
    print(f"[bank] train rows {len(rows)}, dim {emb.image.shape[1]}, encoder {config.CLIP_MODEL}, classes {len(classes)}", flush=True)

    # mined phrases per class, for documentation (same function and settings build_pool uses)
    texts = emb.df["text_caption"].tolist()
    labels = emb.df["label"].to_numpy()
    phrases = {c: mine_class_phrases(texts, labels == c, k=a.lex) for c in classes}
    for c in classes:
        print(f"  {c:16s} n={int((labels == c).sum()):5d}  phrases: {phrases[c][:6]}", flush=True)

    readme = [f"# MAMI-train concept banks (CLIP L/14), prefix `{a.prefix}`", "",
              f"Built {time.strftime('%Y-%m-%d %H:%M')} by `code/bank/build_bank.py`. Calibration: all 10,000 MAMI train memes. "
              f"Mining classes: {', '.join(classes)} (multi-label, one-vs-rest). {a.lex} phrases per class, "
              f"caption clusters and image anchors scaled with K (min {cl.EX_RICH} / {cl.N_IMG}), seed {a.seed}. "
              f"Texts and text embeddings are the watermark-normalised variants (`code/features/textnorm.py`, D-018)."
              + (f" Query-aligned: the twelve queries are mining classes via the induction-half labels"
                 + " (human training judgments, benchmark/qrels/qrels_train.jsonl)"
                 + ", and BLIP captions are appended to the mining text." if a.query_aligned else ""), ""]
    for k in ks:
        t0 = time.time()
        n_img = max(cl.N_IMG, k)                      # scale the unsupervised anchor pools with K
        ex = max(cl.EX_RICH, int(1.5 * k))
        bank = cl.build(emb, trainval, classes=classes, k=k, n_img=n_img, lex=a.lex, ex=ex, seed=a.seed)
        tag = f"{a.prefix}_k{k}"
        bank.to_files(os.path.join(BANK_DIR, f"{tag}.npz"), os.path.join(BANK_DIR, f"{tag}.json"))
        json.dump(phrases, open(os.path.join(BANK_DIR, f"{tag}_phrases.json"), "w", encoding="utf-8"), indent=1)
        written = frames_for(bank, tag)
        n_img_only = sum(1 for m in bank.cmix if m[0] == 0)
        print(f"[bank] K={k}: {len(bank.names)} concepts ({n_img_only} image-only) in {time.time() - t0:.0f}s; "
              f"frames {written}", flush=True)
        readme += [f"## K = {k}: {len(bank.names)} concepts, {n_img_only} image-only", "",
                   "| # | Concept | text members | image members |", "|---|---|---|---|"]
        readme += [f"| {i} | `{nm}` | {m[0]} | {m[1]} |" for i, (nm, m) in enumerate(zip(bank.names, bank.cmix))]
        readme.append("")
    readme += ["Frames under `features/concepts/<tag>/<collection>[_<field>].npz` hold `ids`, `names`, `scores` (N x K), "
               "scores = max(cos(text, centroid), cos(image, centroid)) in the gap-centred space. "
               "WBMS has two frames: `_text_ocr` (used for E4) and `_text_clean` (upper-bound row only)."]
    rp = os.path.join(BANK_DIR, "README.md" if a.prefix == "mami_l14" else f"README_{a.prefix}.md")
    open(rp, "w", encoding="utf-8").write("\n".join(readme) + "\n")
    print(f"[bank] wrote {rp}", flush=True)


if __name__ == "__main__":
    main()

"""Score the systems that need no training judgments on a collection and write one score matrix per system.

    python code/eval/score_systems.py mami_test
    python code/eval/score_systems.py wbms --text ocr      (OCR-only text, the reported setting)
    python code/eval/score_systems.py exist

Output: results/raw/scores/<collection>[_<text>]/<system>.npz with ids and scores (N x 12,
columns Q1..Q12, higher is better) plus manifest.json. Evaluation scripts read these
matrices and never touch features, so every table in the paper comes from the same scores.

Systems: BM25, dense text and CLIP similarity (no labels); the two BM25 variants that read the
concept bank and the zero-shot concept mapping; the category retriever, trained on MAMI's own
category labels; and the vision-language rankers, read from their raw outputs. The systems
trained on the human training judgments are written by code/model/gold_systems.py and
code/model/attr_rules.py. Text parity: every text system sees the watermark-normalised
transcription (MAMI) or normalised OCR (WBMS) plus the BLIP caption; nothing else.
"""
import argparse
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "external"), os.path.join(ROOT, "code", "rules"), os.path.join(ROOT, "code", "eval"),
          os.path.join(ROOT, "code", "model"), os.path.join(ROOT, "code", "features"), os.path.join(ROOT, "code", "baselines")):
    sys.path.insert(0, p)
from nesy import config  # noqa: E402
config.CLIP_MODEL = "openai/clip-vit-large-patch14"
from nesy.symbolic.concept_layer import ConceptBank, _unit  # noqa: E402
import dnf  # noqa: E402
from textnorm import normalize  # noqa: E402
from induce_rules import load_sample, QUERIES, QTEXT  # noqa: E402
from freeze import prompt_columns, bank_columns, clip_arrays, load_blind_prompts, TAG, TAU, FEAT  # noqa: E402
from category_retriever import CATS, PARENTS  # noqa: E402
import collections_ as C  # noqa: E402


SCORES = os.path.join(ROOT, "results", "raw", "scores")


def tok(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def bm25(docs, queries):
    from rank_bm25 import BM25Okapi
    bm = BM25Okapi([tok(d) for d in docs])
    return np.stack([bm.get_scores(tok(q)) for q in queries], 1).astype(np.float32)


def logreg_fit_apply(Xtr, Y, Xte, C_=0.5):
    from sklearn.linear_model import LogisticRegression
    out = np.zeros((len(Xte), Y.shape[1]), np.float32)
    for qi in range(Y.shape[1]):
        if Y[:, qi].sum() < 5:
            continue
        out[:, qi] = LogisticRegression(C=C_, class_weight="balanced", max_iter=3000).fit(Xtr, Y[:, qi]).predict_proba(Xte)[:, 1]
    return out


def minmax(x):
    lo, hi = x.min(0, keepdims=True), x.max(0, keepdims=True)
    return (x - lo) / np.maximum(hi - lo, 1e-9)


def b7_classifiers(tune_ids):
    from sklearn.linear_model import LogisticRegression
    train = C.load("mami_train")
    z = np.load(os.path.join(FEAT, "clip-large-p14", "mami_train.npz"), allow_pickle=False)
    assert list(z["ids"]) == [r["id"] for r in train]
    X = np.concatenate([z["v"], z["u_text_norm"]], 1).astype(np.float32)
    fit = np.array([r["id"] not in tune_ids for r in train])
    return {c: LogisticRegression(C=0.5, class_weight="balanced", max_iter=3000).fit(X[fit], np.array([r[c] for r in train])[fit]) for c in CATS}


def collection_inputs(name, text):
    caps = {}
    for l in open(os.path.join(FEAT, "captions", f"{name}.jsonl"), encoding="utf-8"):
        r = json.loads(l); caps[r["id"]] = r["caption"]
    if name == "mami_test":
        rows = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8") if l.strip()]
        ids = [f"test/{r['file_name']}" for r in rows]
        txt = [normalize(r["text"]) for r in rows]
        V, U = clip_arrays("mami_test", "u_text_norm")
        z_ids = [str(i) for i in np.load(os.path.join(FEAT, "clip-large-p14", "mami_test.npz"), allow_pickle=False)["ids"]]
        bank_coll, score_tag = "mami_test", "mami_test"
    elif name == "exist":
        rows = C.load("exist")
        ids = [r["id"] for r in rows]
        txt = [r["text_norm"] for r in rows]
        V, U = clip_arrays("exist", "u_text_norm")
        z_ids = [str(i) for i in np.load(os.path.join(FEAT, "clip-large-p14", "exist.npz"), allow_pickle=False)["ids"]]
        bank_coll, score_tag = "exist", "exist"
    else:
        rows = C.load("wbms")
        ids = [r["id"] for r in rows]
        txt = [r["text_ocr_norm"] if text == "ocr" else r["text_clean_norm"] for r in rows]
        V, U = clip_arrays("wbms", "u_text_ocr_norm" if text == "ocr" else "u_text_clean_norm")
        z_ids = [str(i) for i in np.load(os.path.join(FEAT, "clip-large-p14", "wbms.npz"), allow_pickle=False)["ids"]]
        bank_coll = score_tag = f"wbms_{text}"
    assert z_ids == ids, "cache order differs from the collection order"
    return ids, txt, [caps[i] for i in ids], V.astype(np.float32), U.astype(np.float32), bank_coll, score_tag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection", choices=["mami_test", "wbms", "exist"])
    ap.add_argument("--text", choices=["ocr", "clean"], default="ocr")
    a = ap.parse_args()
    tag = a.collection if a.collection in ("mami_test", "exist") else f"wbms_{a.text}"
    out = os.path.join(SCORES, tag); os.makedirs(out, exist_ok=True)
    t0 = time.time()

    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    ids, txt, cap, V, U, bank_coll, score_tag = collection_inputs(a.collection, a.text)
    N = len(ids); qtexts = [QTEXT[q] for q in QUERIES]
    zc = np.load(os.path.join(FEAT, "concepts", TAG, f"{bank_coll}.npz"), allow_pickle=False)
    names = [str(n) for n in zc["names"]]; Smax = zc["scores"]
    from nesy.encoders.clip_encoder import encode_texts
    Q = encode_texts(qtexts)
    qsim = _unit(_unit(Q) - bank.mu_t) @ bank.centroids.T
    q_top = [np.argsort(-qsim[qi])[:3] for qi in range(len(QUERIES))]
    q_concepts = [" ".join(names[t].replace("-", " ") for t in top) for top in q_top]
    d_concepts = [" ".join(names[t].replace("-", " ") for t in np.argsort(-Smax[n])[:3]) for n in range(N)]

    systems, notes = {}, {}
    systems["B1 bm25_text"] = bm25(txt, qtexts)
    systems["B1 bm25_text+cap"] = bm25([f"{t} {c}" for t, c in zip(txt, cap)], qtexts)
    from sentence_transformers import SentenceTransformer
    st = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
    D = st.encode([f"{t} {c}" for t, c in zip(txt, cap)], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    systems["B2 dense_text+cap"] = (D @ st.encode(qtexts, normalize_embeddings=True, show_progress_bar=False).T).astype(np.float32)
    Qc = _unit(Q)
    systems["B3 clip_img"] = V @ Qc.T
    systems["B3 clip_txt"] = U @ Qc.T
    systems["B3 clip_sum"] = V @ Qc.T + U @ Qc.T
    systems["B5 bm25_text+cap+concepts"] = bm25([f"{t} {c} {d}" for t, c, d in zip(txt, cap, d_concepts)], qtexts)
    systems["B6 bm25_qexp"] = bm25([f"{t} {c}" for t, c in zip(txt, cap)], [f"{q} {e}" for q, e in zip(qtexts, q_concepts)])

    tune_ids = {r["id"] for r in load_sample() if r["half"] == "tuning"}    # left out of the category classifiers, as in the reported scores
    clfs = b7_classifiers(tune_ids)
    P = {c: clfs[c].predict_proba(np.concatenate([V, U], 1))[:, 1] for c in CATS}
    systems["B7 category"] = np.stack([np.max([P[c] for c in PARENTS[q]], 0) for q in QUERIES], 1).astype(np.float32)
    if a.collection == "mami_test":
        vl = {}
        for l in open(os.path.join(ROOT, "results", "raw", "vlm_qwen3-vl_8b_test.jsonl"), encoding="utf-8"):
            r = json.loads(l)
            if r["status"] == "ok":
                vl[r["id"]] = r["scores"]
        systems["B8 vlm_qwen3-vl-8b"] = np.array([[vl[i][q] if i in vl else 0 for q in QUERIES] for i in ids], np.float32)
        notes["B8 vlm_qwen3-vl-8b"] = f"{sum(i in vl for i in ids)}/{N} memes scored; missing scored 0"
        loc = os.path.join(ROOT, "results", "raw", "vlm_gemma4_31b_test.jsonl")          # B8d: the same weights through Ollama, thinking off
        if os.path.isfile(loc):
            gl = {}
            for l in open(loc, encoding="utf-8"):
                r = json.loads(l)
                if r["status"] == "ok":
                    gl[r["id"]] = r["scores"]
            if len(gl) >= 0.95 * N:
                systems["B8d gemma4-31b local (Ollama, no-think)"] = np.array([[gl[i][q] if i in gl else 0 for q in QUERIES] for i in ids], np.float32)
                notes["B8d gemma4-31b local (Ollama, no-think)"] = f"{len(gl)}/{N} memes scored locally; missing scored 0"
        api = os.path.join(ROOT, "results", "raw", "vlm_gemma-4-31b-it_test.jsonl")
        if os.path.isfile(api):
            ga = {}
            for l in open(api, encoding="utf-8"):
                r = json.loads(l)
                if r["status"] == "ok":
                    ga[r["id"]] = r["scores"]
            if len(ga) >= 0.95 * N:
                systems["B8c gemma-4-31b 0-100 (API)"] = np.array([[ga[i][q] if i in ga else 0 for q in QUERIES] for i in ids], np.float32)
                notes["B8c gemma-4-31b 0-100 (API)"] = f"{len(ga)}/{N} memes scored with the B8 prompt; missing scored 0"

    zs = np.zeros((N, len(QUERIES)), np.float32)
    for qi, top in enumerate(q_top):
        sat = np.ones(N)
        for t in top:
            x = Smax[:, t]; sat *= 1.0 / (1.0 + np.exp(-(x - np.median(x)) / 0.05))
        zs[:, qi] = sat
    systems["ours zero-shot mapper"] = zs
    notes["ours zero-shot mapper"] = {q: [names[t] for t in top] for q, top in zip(QUERIES, q_top)}

    for name, sc in systems.items():
        assert sc.shape == (N, len(QUERIES)), name
        np.savez(os.path.join(out, f"{name.replace(' ', '_').replace('/', '-')}.npz"), ids=np.array(ids), scores=sc.astype(np.float32))
    json.dump({"collection": tag, "n": N, "systems": list(systems), "notes": notes, "bank": TAG,
               "prompts_file": "features/prompts/predicates_blind_union.json", "generated": time.strftime("%Y-%m-%d %H:%M")},
              open(os.path.join(out, "manifest.json"), "w", encoding="utf-8"), indent=1)
    print(f"[scores] {tag}: {len(systems)} systems x {N} docs -> {out}  ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

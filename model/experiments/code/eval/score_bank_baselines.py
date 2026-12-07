"""Re-score the three baselines that read the concept bank (B5, B6, the zero-shot concept mapper) on the
current bank (freeze.TAG / BANK_TAG). The paper's bank is the one mined
with the human training judgments, so every row of the main table reads it.

    python code/eval/score_bank_baselines.py [--collection mami_test]

Overwrites results/raw/scores/<collection>/{B5_bm25_text+cap+concepts,B6_bm25_qexp,ours_zero-shot_mapper}.npz
and records the mapped concepts in results/raw/scores/<collection>/zero_shot_concepts_<tag>.json.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from score_systems import (FEAT, SCORES, TAG, QUERIES, QTEXT, ConceptBank, _unit, bm25, collection_inputs)  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection", default="mami_test", choices=["mami_test", "wbms", "exist"])
    ap.add_argument("--text", choices=["ocr", "clean"], default="ocr")
    a = ap.parse_args()
    tag = a.collection if a.collection in ("mami_test", "exist") else f"wbms_{a.text}"
    out = os.path.join(SCORES, tag); os.makedirs(out, exist_ok=True); t0 = time.time()
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    ids, txt, cap, V, U, bank_coll, _ = collection_inputs(a.collection, a.text)
    N = len(ids); qtexts = [QTEXT[q] for q in QUERIES]
    zc = np.load(os.path.join(FEAT, "concepts", TAG, f"{bank_coll}.npz"), allow_pickle=False)
    names = [str(n) for n in zc["names"]]; Smax = zc["scores"]
    from nesy.encoders.clip_encoder import encode_texts
    Q = encode_texts(qtexts)
    qsim = _unit(_unit(Q) - bank.mu_t) @ bank.centroids.T
    q_top = [np.argsort(-qsim[qi])[:3] for qi in range(len(QUERIES))]
    q_concepts = [" ".join(names[t].replace("-", " ") for t in top) for top in q_top]
    d_concepts = [" ".join(names[t].replace("-", " ") for t in np.argsort(-Smax[n])[:3]) for n in range(N)]
    systems = {}
    systems["B5 bm25_text+cap+concepts"] = bm25([f"{t} {c} {d}" for t, c, d in zip(txt, cap, d_concepts)], qtexts)
    systems["B6 bm25_qexp"] = bm25([f"{t} {c}" for t, c in zip(txt, cap)], [f"{q} {e}" for q, e in zip(qtexts, q_concepts)])
    zs = np.zeros((N, len(QUERIES)), np.float32)
    for qi, top in enumerate(q_top):
        sat = np.ones(N)
        for t in top:
            x = Smax[:, t]; sat *= 1.0 / (1.0 + np.exp(-(x - np.median(x)) / 0.05))
        zs[:, qi] = sat
    systems["ours zero-shot mapper"] = zs
    for name, sc in systems.items():
        assert sc.shape == (N, len(QUERIES)), name
        np.savez(os.path.join(out, f"{name.replace(' ', '_').replace('/', '-')}.npz"), ids=np.array(ids), scores=sc.astype(np.float32))
    json.dump({"bank": TAG, "generated": time.strftime("%Y-%m-%d %H:%M"), "query_concepts": {q: [names[t] for t in top] for q, top in zip(QUERIES, q_top)}},
              open(os.path.join(out, f"zero_shot_concepts_{TAG}.json"), "w", encoding="utf-8"), indent=1)
    print(f"[bank-baselines] bank {TAG}: {list(systems)} -> {out} ({time.time() - t0:.0f}s)")
    for q, top in zip(QUERIES, q_top):
        print(f"  {q}: {[names[t] for t in top]}")


if __name__ == "__main__":
    main()

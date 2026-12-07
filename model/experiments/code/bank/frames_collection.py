"""Concept-score frame for one collection under an existing bank (no bank building).

    python code/bank/frames_collection.py exist --tag mami_l14g_k200 --text-field u_text_norm [--name exist]

Writes features/concepts/<tag>/<name>.npz with ids, names, scores (max over modalities),
scores_txt, scores_img, exactly as build_bank.frames_for does for the built-in collections.
"""
import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "external"))
from nesy import config  # noqa: E402
config.CLIP_MODEL = "openai/clip-vit-large-patch14"
from nesy.symbolic import concept_layer as cl  # noqa: E402

FEAT = os.path.join(ROOT, "features")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("collection")
    ap.add_argument("--tag", default="mami_l14g_k200")
    ap.add_argument("--text-field", default="u_text_norm")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    bank = cl.ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{a.tag}.npz"), os.path.join(FEAT, "concept_bank", f"{a.tag}.json"))
    z = np.load(os.path.join(FEAT, "clip-large-p14", f"{a.collection}.npz"), allow_pickle=False)
    u, v = z[a.text_field].astype(np.float32), z["v"].astype(np.float32)
    S = bank.score(u, v)
    Uc = cl._unit(cl._unit(u) - bank.mu_t); Vc = cl._unit(cl._unit(v) - bank.mu_i)
    St, Si = (Uc @ bank.centroids.T).astype(np.float32), (Vc @ bank.centroids.T).astype(np.float32)
    out = os.path.join(FEAT, "concepts", a.tag, f"{a.name or a.collection}.npz")
    np.savez(out, ids=z["ids"], names=np.array(bank.names), scores=S, scores_txt=St, scores_img=Si)
    print(f"[frames] {out} {S.shape}")


if __name__ == "__main__":
    main()

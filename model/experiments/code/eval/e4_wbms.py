"""E4: cross-dataset generalization on WBMS with label-derived relevance, no retuning.

    python code/eval/e4_wbms.py

Reads results/raw/scores/wbms_ocr/ (every system, OCR-only text: the reported setting) and
results/raw/scores/wbms_clean/ (human transcription: the upper-bound row). Relevance is
binary from the WBMS category labels (PLAN §3.5): Q2 = Kitchen; Q6 = Leadership or Working
(also each alone); Q7 = Shopping (partial match by definition; reported, not headlined).
Explicitness proxy (no LLM involved): the memes whose normalised EasyOCR text is empty
(438 of 2,118) versus the rest; "no words on the image" means no words for any text system.
Reported per query: nDCG@10 and AP over the full collection; recall at 100 of the OCR-empty
relevant memes and of the OCR-present relevant memes on the full ranking; nDCG@10 within
each sub-collection ranked on its own. Ties averaged over random draws as in run_eval.
Writes results/derived/eval/E4_wbms.md and E4_wbms.json.
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "code", "eval"), os.path.join(ROOT, "code", "features")):
    sys.path.insert(0, p)
import metrics as M  # noqa: E402
from run_eval import load_scores  # noqa: E402
import collections_ as C  # noqa: E402

QDEF = [("Q2", "Kitchen", {"kitchen"}), ("Q6", "Leadership+Working", {"leadership", "working"}),
        ("Q6", "Leadership only", {"leadership"}), ("Q6", "Working only", {"working"}), ("Q7", "Shopping (partial)", {"shopping"})]
QIDX = {f"Q{i}": i - 1 for i in range(1, 13)}
HEAD = ["Q2 Kitchen", "Q6 Leadership+Working", "Q6 Leadership only", "Q6 Working only", "Q7 Shopping (partial)"]


def run(systems, rows, draws, rng):
    empty = np.array([not r["text_ocr_norm"].strip() for r in rows])
    labels = np.array([r["label"] for r in rows])
    res = {}
    for name, (ids, S) in systems.items():
        assert ids == [r["id"] for r in rows]
        res[name] = {}
        for q, qname, cats in QDEF:
            rel = np.isin(labels, list(cats)).astype(np.float64)
            s = S[:, QIDX[q]]
            acc = {}
            for _ in range(draws):
                perm = rng.permutation(len(rel)); g, sp, e = rel[perm], s[perm], empty[perm]
                m = {"ndcg@10": M.ndcg(g, sp, 10), "ap": M.ap(g, sp), "r@50": M.recall(g, sp, 50), "r@100": M.recall(g, sp, 100),
                     "r@100 ocr-empty": M.subset_recall(g, sp, e, 100), "r@100 ocr-present": M.subset_recall(g, sp, ~e, 100),
                     "ndcg@10 ocr-empty sub": M.ndcg(g[e], sp[e], 10), "ndcg@10 ocr-present sub": M.ndcg(g[~e], sp[~e], 10),
                     "ap ocr-empty sub": M.ap(g[e], sp[e]), "ap ocr-present sub": M.ap(g[~e], sp[~e])}
                for k, v in m.items():
                    acc.setdefault(k, []).append(v)
            res[name][f"{q} {qname}"] = {k: float(np.nanmean(v)) for k, v in acc.items()}
    return res, int(empty.sum())


def table(res, order, key, cols=HEAD):
    L = ["| System | " + " | ".join(cols) + " | mean (Q2, Q6 L+W, Q7) |", "|---|" + "---|" * (len(cols) + 1)]
    for n in order:
        vals = [res[n][c][key] for c in cols]
        L.append(f"| {n} | " + " | ".join(f"{v:.3f}" for v in vals) + f" | {np.mean([vals[0], vals[1], vals[4]]):.3f} |")
    return L


def main():
    import argparse, glob
    ap = argparse.ArgumentParser(); ap.add_argument("--extra", nargs="*", default=None, help="extra systems name=path.npz; default: every attr_rules_*.npz in the collection's score dir"); a = ap.parse_args()
    rng = np.random.default_rng(0); draws = 20; t0 = time.time()
    rows = C.load("wbms")
    ocr, man = load_scores("wbms_ocr")

    extras = a.extra if a.extra is not None else [f"attr rules ({os.path.basename(f)[11:-4]})={f}" for f in glob.glob(os.path.join(ROOT, "results", "raw", "scores", "wbms_ocr", "attr_rules_*.npz"))]
    for e in extras:
        name, path = e.split("=", 1); z = np.load(path, allow_pickle=False); ocr[name] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64))
    res, n_empty = run(ocr, rows, draws, rng)

    key3 = lambda n: np.mean([res[n][c]["ndcg@10"] for c in (HEAD[0], HEAD[1], HEAD[4])])
    order = sorted(res, key=lambda n: -key3(n))
    counts = {c: int(np.isin([r["label"] for r in rows], list(cats)).sum()) for (q, c, cats) in QDEF}
    out = os.path.join(ROOT, "results", "derived", "eval"); os.makedirs(out, exist_ok=True)
    L = ["# E4 cross-dataset generalization on WBMS (label-derived relevance)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. {len(rows)} memes (12 manifest rows without an image dropped); relevant per query "
         + ", ".join(f"{k} {v}" for k, v in counts.items()) + f". OCR-empty memes {n_empty}. Every system sees normalised EasyOCR text + BLIP caption; "
         f"no system is retuned; supervised rows carry their MAMI training. Concept bank {man['bank']}. Ties averaged over {draws} draws.", "",
         "Relevance is binary and category-shaped, so this is a coarse test: Q2 and Q6 are the queries whose concept coincides with a WBMS category; "
         "Q7 (gold-digging) only partly matches Shopping. The numbers say whether a method transfers, not how well it ranks fine distinctions.", "",
         "## nDCG@10, OCR-only text", ""] + table(res, order, "ndcg@10")
    L += ["", "## AP, OCR-only text", ""] + table(res, order, "ap")
    L += ["", "## Recall at 100 of the OCR-empty relevant memes (explicitness proxy), full ranking", ""] + table(res, order, "r@100 ocr-empty")
    L += ["", "## Recall at 100 of the OCR-present relevant memes, full ranking", ""] + table(res, order, "r@100 ocr-present")
    L += ["", f"## nDCG@10 within the OCR-empty sub-collection ({n_empty} memes, ranked alone)", ""] + table(res, order, "ndcg@10 ocr-empty sub")
    L += ["", f"## nDCG@10 within the OCR-present sub-collection ({len(rows) - n_empty} memes, ranked alone)", ""] + table(res, order, "ndcg@10 ocr-present sub")


    open(os.path.join(out, "E4_wbms.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump({"ocr": res, "counts": counts, "n_empty": n_empty}, open(os.path.join(out, "E4_wbms.json"), "w", encoding="utf-8"), indent=1)
    print("\n".join(L[:8 + len(order)])); print(f"[E4] -> {out}/E4_wbms.md ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

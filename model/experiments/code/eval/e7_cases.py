"""E7 error analysis on the human qrels: recovery, neural-only, over-retrieval and miss cases.

    python code/eval/e7_cases.py --extra "gold rules both=<scores.npz>" "gold B4s clip_logreg=<scores.npz>"

Categories (per query, ranks under the reference and the neural scorer, ties by file order):
    recovery        relevant meme in the reference's top 10 that the neural scorer ranks below 50
    neural_only     relevant meme in the neural top 10 that the reference ranks below 50
    over_retrieval  non-relevant meme in the reference's top 10, split into counter-speech (an optional
                    counter_speech flag), benign (MAMI non-misogynous) and other-harm (misogynous, other query)
    miss            relevant memes whose soft score is below 0.5 (no clause substantially satisfied)
Writes results/derived/eval/E7_cases.md with counts per query and examples (text truncated).
"""
import argparse
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from run_eval import load_scores  # noqa: E402
from qrels import load_qrels, QUERIES  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="gold rules both")
    ap.add_argument("--neural", default="gold B4s clip_logreg")
    ap.add_argument("--qrels", default=os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    ap.add_argument("--extra", nargs="*", default=[], help="extra systems as name=path/to.npz")
    ap.add_argument("--out", default="E7_cases.md")
    ap.add_argument("--counter-speech", default=None, help="optional jsonl with per-meme counter_speech flags; without it every non-relevant slot is benign (non-misogynous by MAMI) or another concept")
    a = ap.parse_args()
    systems, _ = load_scores("mami_test")
    for e in a.extra:
        name, path = e.split("=", 1)
        z = np.load(path, allow_pickle=False); systems[name] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64))
    ids, S = systems[a.ref]; _, SN = systems[a.neural]
    grades, expl, _ = load_qrels(a.qrels)
    pool = {f"test/{r['file_name']}": r for r in map(json.loads, open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8"))}
    cs = {}
    if a.counter_speech:                          # optional per-meme counter-speech flags (id -> bool); the human judgments carry none (D-026)
        for l in open(a.counter_speech, encoding="utf-8"):
            r = json.loads(l)
            if r.get("status", "ok") == "ok":
                cs[f"test/{r['file_name']}"] = bool(r.get("counter_speech"))
    fired = S >= 0.5                                # soft score at or above the noisy-OR half point: at least one clause substantially satisfied
    rows, ex = [], {"recovery": [], "neural_only": [], "counter_speech": [], "benign": [], "other_harm": [], "miss": []}
    tot = {k: 0 for k in ex}
    for qi, q in enumerate(QUERIES):
        g = np.array([grades.get((i, q), 0) for i in ids])
        rk = np.argsort(np.argsort(-S[:, qi], kind="stable")) + 1; rn = np.argsort(np.argsort(-SN[:, qi], kind="stable")) + 1
        c = {k: 0 for k in ex}
        for d in range(len(ids)):
            t = pool[ids[d]]["text"][:70].replace("|", "/")
            if g[d] >= 1 and rk[d] <= 10 and rn[d] > 50:
                c["recovery"] += 1; ex["recovery"].append(f"{q} g={int(g[d])} ours#{rk[d]} neural#{rn[d]}: {t}")
            if g[d] >= 1 and rn[d] <= 10 and rk[d] > 50:
                c["neural_only"] += 1; ex["neural_only"].append(f"{q} g={int(g[d])} neural#{rn[d]} ours#{rk[d]}: {t}")
            if g[d] == 0 and rk[d] <= 10:
                k = "counter_speech" if cs.get(ids[d]) else ("benign" if pool[ids[d]]["misogynous"] == 0 else "other_harm")
                c[k] += 1; ex[k].append(f"{q} ours#{rk[d]}: {t}")
            if g[d] >= 1 and not fired[d, qi]:
                c["miss"] += 1
        for k in c:
            tot[k] += c[k]
        rows.append((q, int((g >= 1).sum()), c))
    L = ["# E7 error analysis (human qrels v1)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Reference `{a.ref}`, neural `{a.neural}`. Ranks with stable ties.", "",
         "| Query | relevant | recovery | neural-only | over-retrieval: counter-speech | benign | other harm | relevant with soft score below 0.5 |",
         "|---|---|---|---|---|---|---|---|"]
    for q, n, c in rows:
        L.append(f"| {q} | {n} | {c['recovery']} | {c['neural_only']} | {c['counter_speech']} | {c['benign']} | {c['other_harm']} | {c['miss']} |")
    L.append(f"| all | {sum(n for _, n, _ in rows)} | {tot['recovery']} | {tot['neural_only']} | {tot['counter_speech']} | {tot['benign']} | {tot['other_harm']} | {tot['miss']} |")
    for k, title in (("recovery", "Recovery cases (rules find, neural misses)"), ("neural_only", "Neural-only cases"), ("counter_speech", "Over-retrieval: counter-speech in the top 10"),
                     ("benign", "Over-retrieval: benign confounders (MAMI non-misogynous)"), ("other_harm", "Over-retrieval: misogynous but another concept")):
        L += ["", f"## {title} ({len(ex[k])})", ""] + [f"- {e}" for e in ex[k][:25]]
    out = os.path.join(ROOT, "results", "derived", "eval", a.out)
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:20])); print(f"[E7] -> {out}")


if __name__ == "__main__":
    main()

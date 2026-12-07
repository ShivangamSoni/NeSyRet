"""E4b: third collection, EXIST 2024 memes (English training split), vote-derived graded relevance.

    python code/eval/e4_exist.py

Relevance for a query is the number of the six annotators who assigned the meme a task-6
category that the query's concept falls under: 4 or more of 6 -> grade 2, 2 or 3 -> grade 1,
else 0. Mapping (PLAN §3.5, optional third collection): Q8 <- IDEOLOGICAL-INEQUALITY;
Q3 and Q12 <- OBJECTIFICATION; Q10 <- SEXUAL-VIOLENCE or MISOGYNY-NON-SEXUAL-VIOLENCE;
Q1, Q2, Q4, Q6, Q7, Q11 <- STEREOTYPING-DOMINANCE (the whole stereotype family shares one
category, so each of those queries is scored against a super-set of its concept; the
"stereotype family" row ranks by the max of the six query scores, a disjunctive query).
Q5 and Q9 have no EXIST counterpart. Every system reads the organisers' transcription plus
the BLIP caption; nothing is retuned. Ties averaged over random draws. Writes
results/derived/eval/E4_exist.md and .json.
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

QIDX = {f"Q{i}": i - 1 for i in range(1, 13)}
QMAP = {"Q8": {"IDEOLOGICAL-INEQUALITY"}, "Q3": {"OBJECTIFICATION"}, "Q12": {"OBJECTIFICATION"},
        "Q10": {"SEXUAL-VIOLENCE", "MISOGYNY-NON-SEXUAL-VIOLENCE"},
        **{q: {"STEREOTYPING-DOMINANCE"} for q in ("Q1", "Q2", "Q4", "Q6", "Q7", "Q11")}}
FAMILY = ["Q1", "Q2", "Q4", "Q6", "Q7", "Q11"]
HEAD = ["Q8 ideological", "Q3 objectification", "Q12 objectification", "Q10 violence", "stereotype family (max)"] + [f"{q} stereotyping" for q in FAMILY]


def grades_for(rows, cats):
    n = np.array([sum(1 for a in r["ann_cats"] if set(a) & cats) for r in rows])
    return np.where(n >= 4, 2.0, np.where(n >= 2, 1.0, 0.0))


def main():
    import argparse, glob
    ap = argparse.ArgumentParser(); ap.add_argument("--extra", nargs="*", default=None, help="extra systems name=path.npz; default: every attr_rules_*.npz in the collection's score dir"); a = ap.parse_args()
    rng = np.random.default_rng(0); draws = 20; t0 = time.time()
    rows = C.load("exist")
    systems, man = load_scores("exist")
    extras = a.extra if a.extra is not None else [f"attr rules ({os.path.basename(f)[11:-4]})={f}" for f in glob.glob(os.path.join(ROOT, "results", "raw", "scores", "exist", "attr_rules_*.npz"))]
    for e in extras:
        name, path = e.split("=", 1); z = np.load(path, allow_pickle=False); systems[name] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64))
    cols = [("Q8 ideological", "Q8"), ("Q3 objectification", "Q3"), ("Q12 objectification", "Q12"), ("Q10 violence", "Q10"), ("stereotype family (max)", "family")] + [(f"{q} stereotyping", q) for q in FAMILY]
    G = {c: grades_for(rows, QMAP[q if q != "family" else "Q2"]) for c, q in cols}
    counts = {c: (int((G[c] >= 1).sum()), int((G[c] == 2).sum())) for c, _ in cols}
    res = {}
    for name, (ids, S) in systems.items():
        assert ids == [r["id"] for r in rows]
        res[name] = {}
        for c, q in cols:
            s = S[:, [QIDX[x] for x in FAMILY]].max(1) if q == "family" else S[:, QIDX[q]]
            acc = {}
            for _ in range(draws):
                perm = rng.permutation(len(s)); g, sp = G[c][perm], s[perm]
                m = {"ndcg@10": M.ndcg(g, sp, 10), "ndcg@20": M.ndcg(g, sp, 20), "ap": M.ap(g, sp), "r@50": M.recall(g, sp, 50), "r@100": M.recall(g, sp, 100)}
                for k, v in m.items():
                    acc.setdefault(k, []).append(v)
            res[name][c] = {k: float(np.mean(v)) for k, v in acc.items()}
    head4 = ["Q8 ideological", "Q3 objectification", "Q10 violence", "stereotype family (max)"]
    key = lambda n: np.mean([res[n][c]["ndcg@10"] for c in head4])
    order = sorted(res, key=lambda n: -key(n))

    def table(metric):
        L = ["| System | " + " | ".join(HEAD) + " | mean of 4 categories |", "|---|" + "---|" * (len(HEAD) + 1)]
        for n in order:
            L.append(f"| {n} | " + " | ".join(f"{res[n][c][metric]:.3f}" for c in HEAD) + f" | {np.mean([res[n][c][metric] for c in head4]):.3f} |")
        return L
    out = os.path.join(ROOT, "results", "derived", "eval")
    L = ["# E4b third collection: EXIST 2024 memes (vote-derived graded relevance)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. {len(rows)} English memes, six annotators each. Grade 2 = 4+ annotators assign a category under the query's concept, "
         "grade 1 = 2 or 3, else 0. Relevant (grade 2) per column: " + ", ".join(f"{c} {a} ({b})" for c, (a, b) in counts.items()) + ". "
         f"Text = organisers' transcription + BLIP caption for every system; no retuning; concept bank {man['bank']}. The 'mean of 4 categories' uses Q8, Q3, Q10 and the stereotype family. "
         "Six stereotype queries share one category, so their individual columns measure a super-set of each concept.", "",
         "## nDCG@10 (graded)", ""] + table("ndcg@10") + ["", "## AP (grade >= 1)", ""] + table("ap") + ["", "## Recall at 100", ""] + table("r@100")
    open(os.path.join(out, "E4_exist.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump({"res": res, "counts": counts}, open(os.path.join(out, "E4_exist.json"), "w", encoding="utf-8"), indent=1)
    print("\n".join(L[:8 + len(order)])); print(f"[E4b] -> {out}/E4_exist.md ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

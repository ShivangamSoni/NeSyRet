"""Analyses of the online appendix, from the released score files, artefacts and judgments (CPU only).

    python code/eval/appendix_analyses.py        (run from experiments/; writes results/derived/eval/appendix_analyses.md)

1. Paired comparison of NeSyRet (and of the cascade) with the direct VLM ranker, over the twelve queries.
2. How much of the averaged ranking score is carried by the clauses that the explanation displays.
3. Removing one clause of the Q6 formula and re-ranking.
"""
import io
import itertools
import os
import sys

import numpy as np

X = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))    # experiments/
M = os.path.dirname(X)                                                             # model/
sys.path.insert(0, os.path.join(M, "src"))
from nesyret import config, data                      # noqa: E402
from nesyret.metrics import evaluate                  # noqa: E402
from nesyret.scoring import RuleModel, parse, _col    # noqa: E402

Q = list(config.QUERIES); OUT = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.append(s)


def paired(a, b, n_boot=20000):
    """a, b: per-query values. -> mean difference, exact two-sided sign-flip p, bootstrap 95% interval over queries, wins, losses."""
    d = np.array(a, float) - np.array(b, float); d = d[~np.isnan(d)]; n = len(d); obs = abs(d.mean())
    p = np.mean([abs((d * np.array(s)).mean()) >= obs - 1e-12 for s in itertools.product([1, -1], repeat=n)])
    rng = np.random.default_rng(0); bs = [d[rng.integers(0, n, n)].mean() for _ in range(n_boot)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return d.mean(), p, lo, hi, int((d > 1e-9).sum()), int((d < -1e-9).sum()), n


# ------------------------------------------------------------------ 1. paired comparisons
def part1(grades, expl):
    say("## 1. Paired comparisons over the twelve queries\n")
    S = os.path.join(X, "results", "raw", "scores", "mami_test")
    files = {"NeSyRet": "gold_rules_both.npz", "Gemma API": "B8c_gemma-4-31b_0-100_(API).npz", "Gemma local": "B8d_gemma4-31b_local_(Ollama,_no-think).npz",
             "predicate head": "gold_attr_head.npz"}
    sc = {}
    for k, fn in files.items():
        z = np.load(os.path.join(S, fn), allow_pickle=True); sc[k] = (list(map(str, z["ids"])), z["scores"].astype(np.float64))
    ids = sc["NeSyRet"][0]
    for k in sc:
        assert sc[k][0] == ids, k
    # the cascade: the VLM (API) re-orders the top K of NeSyRet, ties by the first-stage score (as code/eval/cascade.py)
    for K in (20, 50):
        S1, S2 = sc["NeSyRet"][1], sc["Gemma API"][1]; R = np.zeros_like(S1)
        for qi in range(len(Q)):
            order = np.argsort(-S1[:, qi], kind="stable"); top, rest = order[:K], order[K:]
            top = top[np.lexsort((-S1[top, qi], -S2[top, qi]))]; R[np.concatenate([top, rest]), qi] = -np.arange(len(order))
        sc[f"cascade K={K}"] = (ids, R)
    res = {k: evaluate(v[1], ids, grades, expl, draws=config.DRAWS, seed=0) for k, v in sc.items()}
    keys = [("ndcg@10", "nDCG@10"), ("ap", "MAP"), ("ndcg@10_implicit_only", "implicit-only nDCG@10"), ("ndcg@10_explicit_only", "explicit-only nDCG@10"), ("implicit_r@20", "implicit R@20")]
    say("Macro averages recomputed here (20 tie-breaking orders, each system on its own):\n")
    say("| System | " + " | ".join(l for _, l in keys) + " |"); say("|---|" + "---|" * len(keys))
    for k in sc:
        say(f"| {k} | " + " | ".join(f"{res[k]['macro'][m]:.3f}" for m, _ in keys) + " |")
    say("\nPer-query nDCG@10:\n"); say("| System | " + " | ".join(Q) + " |"); say("|---|" + "---|" * len(Q))
    for k in sc:
        say(f"| {k} | " + " | ".join(f"{res[k]['per_query'][q]['ndcg@10']:.2f}" for q in Q) + " |")
    say("\nPer-query implicit-only nDCG@10 (number of implicit relevant memes in brackets):\n"); say("| System | " + " | ".join(f"{q} ({res['NeSyRet']['per_query'][q]['n_implicit']})" for q in Q) + " |"); say("|---|" + "---|" * len(Q))
    for k in ("NeSyRet", "Gemma API", "Gemma local"):
        say(f"| {k} | " + " | ".join(f"{res[k]['per_query'][q]['ndcg@10_implicit_only']:.2f}" for q in Q) + " |")
    say("\nPaired differences (A minus B), exact sign-flip test, bootstrap 95% interval over queries:\n")
    say("| A | B | metric | A | B | difference | 95% interval | p | A higher / B higher |"); say("|---|---|---|---|---|---|---|---|---|")
    pairs = [("NeSyRet", "Gemma API"), ("NeSyRet", "Gemma local"), ("cascade K=20", "Gemma API"), ("cascade K=20", "NeSyRet"), ("cascade K=50", "Gemma API"), ("NeSyRet", "predicate head")]
    for a, b in pairs:
        for m, l in (keys if a == "NeSyRet" and b.startswith("Gemma") else keys[:2]):
            va = [res[a]["per_query"][q][m] for q in Q]; vb = [res[b]["per_query"][q][m] for q in Q]
            d, p, lo, hi, w, ls, n = paired(va, vb)
            say(f"| {a} | {b} | {l} | {np.nanmean(va):.3f} | {np.nanmean(vb):.3f} | {d:+.3f} | {lo:+.3f} to {hi:+.3f} | {p:.3f} | {w} / {ls} |")
    # how much the tie-breaking moves the VLM
    for k in ("Gemma API", "Gemma local", "NeSyRet"):
        v = [evaluate(sc[k][1], ids, grades, expl, draws=config.DRAWS, seed=s)["macro"]["ndcg@10"] for s in range(1, 11)]
        ties = np.mean([len(np.unique(sc[k][1][:, qi])) for qi in range(len(Q))])
        say(f"\nTie-breaking spread of {k}: macro nDCG@10 over ten other sets of 20 orders ranges {min(v):.3f} to {max(v):.3f} ({ties:.0f} distinct score values per query on average).")
    # the same tests with the expected value over many tie-breaking orders, which removes the dependence on the draw
    say("\nWith 500 tie-breaking orders per system (stable to the third decimal):\n")
    say("| A | B | metric | A | B | difference | 95% interval | p | A higher / B higher |"); say("|---|---|---|---|---|---|---|---|---|")
    big = {k: evaluate(sc[k][1], ids, grades, expl, draws=500, seed=1) for k in ("NeSyRet", "Gemma API", "Gemma local", "cascade K=20", "cascade K=50")}
    for a, b in pairs[:5]:
        for m, l in (keys if a == "NeSyRet" else keys[:1]):
            va = [big[a]["per_query"][q][m] for q in Q]; vb = [big[b]["per_query"][q][m] for q in Q]
            d, p, lo, hi, w, ls, n = paired(va, vb)
            say(f"| {a} | {b} | {l} | {np.nanmean(va):.3f} | {np.nanmean(vb):.3f} | {d:+.3f} | {lo:+.3f} to {hi:+.3f} | {p:.3f} | {w} / {ls} |")
    return sc, res


# ------------------------------------------------------------------ 2. score carried by the displayed clauses
def clause_sat(formula_q, F, tau):
    """-> soft satisfaction (N x C), hard firing (N x C), weights (C)."""
    N = len(F); sat = np.ones((N, len(formula_q))); fire = np.ones((N, len(formula_q)), bool); w = np.zeros(len(formula_q))
    for c, cl in enumerate(formula_q):
        w[c] = float(cl["weight"])
        for lit in cl["literals"]:
            feat, cut, neg = parse(lit); x = _col(F, feat); s = 1.0 / (1.0 + np.exp(-(x - cut) / tau))
            sat[:, c] *= (1.0 - s) if neg else s; fire[:, c] &= ((x > cut) != neg)
    return sat, fire, w


def part2(grades, expl):
    say("\n## 2. How much of the ranking score the displayed explanation carries\n")
    m = RuleModel(); F, ids = m.frame_for("mami_test"); S = m.score(F); N = len(ids)
    lits = sum(len(cl["literals"]) for f in m.formulas for q in Q for cl in f[q]); neg = sum(parse(l)[2] for f in m.formulas for q in Q for cl in f[q] for l in cl["literals"])
    same = all([sorted(parse(l)[0] for l in cl["literals"]) for cl in m.formulas[0][q]] == [sorted(parse(l)[0] for l in cl["literals"]) for cl in f[q]] for f in m.formulas for q in Q)
    say(f"The three seeds hold {lits} literals in total; {neg} of them are negated. All seeds have the same clauses (same predicates): {same}.")
    say(f"Clauses per formula: " + ", ".join(f"{q} {len(m.formulas[0][q])}" for q in Q) + ".\n")
    SE = np.zeros_like(S); STOP = np.zeros_like(S); rows = []; hardS = np.zeros_like(S); anyfire_rel = []
    for qi, q in enumerate(Q):
        per = [clause_sat(f[q], F, m.tau) for f in m.formulas]; fire0 = per[0][1]; w0 = per[0][2]
        full = np.mean([1 - np.prod(1 - w * sat, 1) for sat, _, w in per], 0)
        assert np.allclose(full, S[:, qi], atol=1e-5)
        shown = np.mean([1 - np.prod(1 - w * sat * fire0, 1) for sat, _, w in per], 0)          # only the clauses the first seed's explanation lists
        heaviest = np.argmax(np.where(fire0, w0, -1), 1); onehot = np.zeros_like(fire0); onehot[np.arange(N), heaviest] = True; onehot &= fire0
        top1 = np.mean([1 - np.prod(1 - w * sat * onehot, 1) for sat, _, w in per], 0)
        SE[:, qi] = shown; STOP[:, qi] = top1; hardS[:, qi] = np.where(fire0, w0, 0).max(1)
        g = np.array([grades.get((i, q), 0) for i in ids]); anyfire_rel.append((int((fire0.any(1) & (g >= 1)).sum()), int((g >= 1).sum()), int(fire0.any(1).sum())))
        for d in np.argsort(-S[:, qi], kind="stable")[:10]:
            rows.append({"q": q, "s": full[d], "shown": shown[d], "top1": top1[d], "n_fired": int(fire0[d].sum()), "n_fired_any_seed": int(np.any([p[1][d] for p in per], 0).sum()),
                         "same_fired": all((p[1][d] == fire0[d]).all() for p in per), "grade": int(g[d])})
    s = np.array([r["s"] for r in rows]); sh = np.array([r["shown"] for r in rows]); t1 = np.array([r["top1"] for r in rows]); nf = np.array([r["n_fired"] for r in rows])
    share = sh / s; share1 = t1 / s
    say(f"The 120 memes in the twelve top tens (ranked by the averaged score):\n")
    say(f"- mean averaged score {s.mean():.3f}; mean score from the displayed clauses alone {sh.mean():.3f}; mean score from the single heaviest displayed clause {t1.mean():.3f}")
    say(f"- share of the score carried by the displayed clauses: mean {share.mean():.1%}, median {np.median(share):.1%}, minimum {share.min():.1%}; at least 90% for {(share >= 0.9).sum()} memes, at least 95% for {(share >= 0.95).sum()}, below 50% for {(share < 0.5).sum()}")
    say(f"- share carried by the single clause that the qualitative table shows: mean {share1.mean():.1%}, median {np.median(share1):.1%}")
    say(f"- memes with no strictly satisfied clause (empty explanation): {(nf == 0).sum()}; displayed clauses per meme: mean {nf.mean():.2f}, range {nf.min()} to {nf.max()}")
    say(f"- part of the score that comes from clauses that do not strictly fire: mean {(s - sh).mean():.3f}, median {np.median(s - sh):.3f}, maximum {(s - sh).max():.3f}")
    say(f"- memes for which the three seeds fire exactly the same clauses: {sum(r['same_fired'] for r in rows)} of 120")
    say("\nPer query (means over its top ten):\n"); say("| Query | score | from displayed clauses | share | from heaviest clause | clauses displayed | empty |"); say("|---|---|---|---|---|---|---|")
    for q in Q:
        rr = [r for r in rows if r["q"] == q]
        say(f"| {q} | {np.mean([r['s'] for r in rr]):.3f} | {np.mean([r['shown'] for r in rr]):.3f} | {np.mean([r['shown'] / r['s'] for r in rr]):.1%} | {np.mean([r['top1'] for r in rr]):.3f} | {np.mean([r['n_fired'] for r in rr]):.1f} | {sum(r['n_fired'] == 0 for r in rr)} |")
    say("\nBy the judges' grade of the retrieved meme:\n"); say("| Grade | memes | share from displayed clauses |"); say("|---|---|---|")
    for gname, test in (("relevant (1 or 2)", lambda r: r["grade"] >= 1), ("non-relevant", lambda r: r["grade"] == 0)):
        rr = [r for r in rows if test(r)]; say(f"| {gname} | {len(rr)} | {np.mean([r['shown'] / r['s'] for r in rr]):.1%} |")
    # ranking the whole collection with the displayed clauses only, and with the strict reading
    e_full = evaluate(S, ids, grades, expl); e_shown = evaluate(SE, ids, grades, expl); e_top = evaluate(STOP, ids, grades, expl); e_hard = evaluate(hardS, ids, grades, expl)
    ov = np.mean([len(set(np.argsort(-S[:, qi], kind="stable")[:10]) & set(np.argsort(-SE[:, qi], kind="stable")[:10])) / 10 for qi in range(len(Q))])
    say("\nRanking the whole collection in four ways (macro nDCG@10 / MAP):\n"); say("| Score used to rank | nDCG@10 | MAP |"); say("|---|---|---|")
    say(f"| full averaged soft score (the model) | {e_full['macro']['ndcg@10']:.3f} | {e_full['macro']['ap']:.3f} |")
    say(f"| soft score of the strictly satisfied clauses only (what the explanation lists) | {e_shown['macro']['ndcg@10']:.3f} | {e_shown['macro']['ap']:.3f} |")
    say(f"| soft score of the single heaviest satisfied clause | {e_top['macro']['ndcg@10']:.3f} | {e_top['macro']['ap']:.3f} |")
    say(f"| strict reading: weight of the heaviest satisfied clause (first seed) | {e_hard['macro']['ndcg@10']:.3f} | {e_hard['macro']['ap']:.3f} |")
    say(f"\nTop-ten overlap between the full score and the displayed-clauses score: {ov:.1%}.")
    dist = np.mean([len(np.unique(hardS[:, qi])) for qi in range(len(Q))]); firing = np.mean([a[2] for a in anyfire_rel])
    say(f"Under the strict reading a query has on average {dist:.1f} distinct score values, and {firing:.0f} of the 1,000 memes satisfy at least one clause, so its top ten is decided mostly by tie-breaking.")
    say(f"Relevant test memes that strictly satisfy at least one clause of their query: {sum(a[0] for a in anyfire_rel)} of {sum(a[1] for a in anyfire_rel)} ({sum(a[0] for a in anyfire_rel) / sum(a[1] for a in anyfire_rel):.1%}).")
    return m, F, ids, S


# ------------------------------------------------------------------ 3. editing the Q6 formula
def part3(m, F, ids, S, grades, expl):
    say("\n## 3. Editing a formula: removing one clause of Q6\n")
    q = "Q6"; qi = Q.index(q); g = np.array([grades.get((i, q), 0) for i in ids]); base = evaluate(S, ids, grades, expl)
    sat, fire0, w0 = clause_sat(m.formulas[0][q], F, m.tau); top = np.argsort(-S[:, qi], kind="stable")[:10]
    say("The Q6 formula (first seed):\n")
    for c, cl in enumerate(m.formulas[0][q], 1):
        say(f"{c}. " + " AND ".join(parse(l)[0].split('"')[1] + (" (absent)" if parse(l)[2] else "") for l in cl["literals"]) + f"  [weight {cl['weight']:.2f}; satisfied by {int(fire0[:, c - 1].sum())} test memes, {int((fire0[:, c - 1] & (g >= 1)).sum())} of them relevant]")
    say("\nIts top ten: " + "; ".join(f"{ids[d].split('/')[1]} grade {g[d]} clauses {[int(c) + 1 for c in np.where(fire0[d])[0]]}" for d in top))
    say(f"\n| Formula | Q6 nDCG@10 | Q6 MAP | non-relevant in the Q6 top ten | macro nDCG@10 |"); say("|---|---|---|---|---|")
    say(f"| as trained | {base['per_query'][q]['ndcg@10']:.3f} | {base['per_query'][q]['ap']:.3f} | {int((g[top] == 0).sum())} | {base['macro']['ndcg@10']:.3f} |")
    from nesyret.scoring import soft
    for c in range(len(m.formulas[0][q])):
        fs = [dict(f, **{q: [cl for i, cl in enumerate(f[q]) if i != c]}) for f in m.formulas]
        S2 = np.mean([soft(f, F, m.tau) for f in fs], 0); e = evaluate(S2, ids, grades, expl); t2 = np.argsort(-S2[:, qi], kind="stable")[:10]
        say(f"| without clause {c + 1} | {e['per_query'][q]['ndcg@10']:.3f} | {e['per_query'][q]['ap']:.3f} | {int((g[t2] == 0).sum())} | {e['macro']['ndcg@10']:.3f} |")


def main():
    grades, expl = data.load_qrels()
    say("# Analyses of the online appendix\n")
    part1(grades, expl)
    m, F, ids, S = part2(grades, expl)
    part3(m, F, ids, S, grades, expl)
    io.open(os.path.join(X, "results", "derived", "eval", "appendix_analyses.md"), "w", encoding="utf-8", newline="\n").write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()

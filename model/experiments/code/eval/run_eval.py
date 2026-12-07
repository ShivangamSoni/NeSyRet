"""E1 / E2 evaluation of every scored system on the MAMI test collection against a qrels file.

    python code/eval/run_eval.py --qrels benchmark/qrels/qrels_v1.jsonl --tag v1 [--subset S]

Reads results/raw/scores/mami_test/*.npz (code/eval/score_systems.py). Writes
results/derived/eval/<tag>/E1.md, E2.md, metrics.json.

Ties. Several systems emit many equal scores (hard rule firing, the VLM's coarse grades).
Every metric is averaged over --draws random tie-breaking permutations of the documents
(seeded), never broken by file order; the per-system spread over draws is reported.

Statistics (PLAN §7). Across topics: paired bootstrap over the 12 queries of the difference
between each system and the reference (--ref, default "gold rules clip", passed with --extra), 95% interval and the
share of resamples where the difference is <= 0; the query set is small, so the intervals
are wide by design. Within topic: per-query bootstrap over documents of nDCG@10 for the
reference, 95% interval, and the same for the paired difference to the best baseline.

E2. Implicit and explicit recall at 20 over the full ranking (headline); nDCG@10 on the
implicit-only qrels with the explicit-relevant documents removed from the collection, and
the converse; both again on the blind subset S alone (rankings restricted to S memes).
Unjudged pairs count as not relevant; the coverage line says how many there are.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
import metrics as M  # noqa: E402
from qrels import load_qrels, QUERIES  # noqa: E402

SCORES = os.path.join(ROOT, "results", "raw", "scores")
E1_KEYS = ["ndcg@10", "ndcg@20", "ap", "rr", "r@50", "r@100", "p@10"]
E2_KEYS = ["implicit_r@20", "explicit_r@20", "ndcg@10_implicit_only", "ndcg@10_explicit_only"]


def load_scores(coll):
    d = os.path.join(SCORES, coll)
    man = json.load(open(os.path.join(d, "manifest.json"), encoding="utf-8"))
    out = {}
    for name in man["systems"]:
        z = np.load(os.path.join(d, f"{name.replace(' ', '_').replace('/', '-')}.npz"), allow_pickle=False)
        out[name] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64))
    return out, man


def query_metrics(g, imp, s, rng, draws):
    """All metrics for one query, averaged over random tie-breaking draws. g: grades, imp: implicit mask, s: scores."""
    acc = {}
    n = len(g)
    for _ in range(draws):
        perm = rng.permutation(n)
        gp, ip, sp = g[perm], imp[perm], s[perm]
        m = M.all_metrics(gp, sp, ip)
        m["r@100"] = M.recall(gp, sp, 100)
        # implicit-only / explicit-only qrels with the other subset's relevant documents removed
        rel = gp >= 1
        keep_i = ~(rel & ~ip); keep_e = ~(rel & ip)
        m["ndcg@10_implicit_only"] = M.ndcg(gp[keep_i], sp[keep_i], 10) if (rel & ip).any() else np.nan
        m["ndcg@10_explicit_only"] = M.ndcg(gp[keep_e], sp[keep_e], 10) if (rel & ~ip).any() else np.nan
        for k, v in m.items():
            acc.setdefault(k, []).append(v)
    return {k: float(np.nanmean(v)) for k, v in acc.items()}, {k: float(np.nanstd(v)) for k, v in acc.items()}


def evaluate_all(systems, grades, expl, doc_ids, rng, draws):
    """-> per-system {query: metrics}, spread over draws."""
    G = {q: np.array([grades.get((i, q), 0) for i in doc_ids], np.float64) for q in QUERIES}
    I = {q: np.array([expl.get((i, q)) == "implicit" for i in doc_ids]) for q in QUERIES}
    res, spread = {}, {}
    for name, (ids, S) in systems.items():
        pos = {i: n for n, i in enumerate(ids)}
        rows = [pos[i] for i in doc_ids]
        res[name], spread[name] = {}, {}
        for qi, q in enumerate(QUERIES):
            res[name][q], spread[name][q] = query_metrics(G[q], I[q], S[rows, qi], rng, draws)
    return res, spread


def macro(res, key):
    return {n: float(np.nanmean([res[n][q][key] for q in QUERIES])) for n in res}


def topic_bootstrap(res, ref, key, rng, B=10000):
    """Paired bootstrap over queries of mean(sys) - mean(ref)."""
    out = {}
    r = np.array([res[ref][q][key] for q in QUERIES])
    for n in res:
        s = np.array([res[n][q][key] for q in QUERIES]); d = s - r
        d = d[~np.isnan(d)]
        if len(d) == 0:
            continue
        idx = rng.integers(0, len(d), (B, len(d)))
        bs = d[idx].mean(1)
        out[n] = {"diff": float(d.mean()), "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)),
                  "p_le0": float((bs <= 0).mean()), "wins": int((d > 0).sum()), "losses": int((d < 0).sum())}
    return out


def doc_bootstrap(systems, grades, doc_ids, names, rng, B=1000, k=10):
    """Per-query bootstrap over documents of nDCG@10 for each named system (stable tie-break inside, cheap)."""
    out = {n: {} for n in names}
    for q in QUERIES:
        g = np.array([grades.get((i, q), 0) for i in doc_ids], np.float64)
        cols = {}
        for n in names:
            ids, S = systems[n]; pos = {i: r for r, i in enumerate(ids)}
            cols[n] = S[[pos[i] for i in doc_ids], QUERIES.index(q)]
        N = len(g); vals = {n: [] for n in names}
        for _ in range(B):
            idx = rng.integers(0, N, N)
            for n in names:
                vals[n].append(M.ndcg(g[idx], cols[n][idx] + rng.random(N) * 1e-9, k))
        for n in names:
            v = np.array(vals[n]); out[n][q] = (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)))
        if len(names) == 2:
            d = np.array(vals[names[0]]) - np.array(vals[names[1]])
            out.setdefault("diff", {})[q] = (float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)), float((d <= 0).mean()))
    return out


def table(res, keys, order, fmt="{:.3f}"):
    L = ["| System | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for n in order:
        L.append(f"| {n} | " + " | ".join(fmt.format(np.nanmean([res[n][q][k] for q in QUERIES])) for k in keys) + " |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qrels", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--collection", default="mami_test")
    ap.add_argument("--ref", default="gold rules clip")
    ap.add_argument("--draws", type=int, default=20)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--extra", nargs="*", default=[], help="extra systems as name=path/to.npz (ids, scores), e.g. gold-CV attribute rules")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    systems, man = load_scores(a.collection)
    for e in a.extra:
        name, path = e.split("=", 1)
        z = np.load(path, allow_pickle=False); systems[name] = ([str(i) for i in z["ids"]], z["scores"].astype(np.float64))
    grades, expl, meta = load_qrels(a.qrels)
    doc_ids = list(systems[a.ref][0])
    judged = sum(1 for i in doc_ids for q in QUERIES if (i, q) in grades)
    s_ids = sorted({i for (i, q), r in meta.items() if r.get("block") == "S"})          # memes of the doubly judged subset S
    t0 = time.time()
    res, spread = evaluate_all(systems, grades, expl, doc_ids, rng, a.draws)
    res_S, _ = evaluate_all(systems, grades, expl, s_ids, rng, a.draws)
    order = sorted(res, key=lambda n: -macro(res, "ndcg@10")[n])
    boot = topic_bootstrap(res, a.ref, "ndcg@10", rng)
    boot_impl = topic_bootstrap(res, a.ref, "implicit_r@20", rng)
    boot_impl_ndcg = topic_bootstrap(res, a.ref, "ndcg@10_implicit_only", rng)
    boot_expl_ndcg = topic_bootstrap(res, a.ref, "ndcg@10_explicit_only", rng)
    # pooled (document-level) implicit and explicit recall at 20: all implicit-relevant pairs over all queries
    pooled = {}
    for name, (ids, S) in systems.items():
        pos = {i: n for n, i in enumerate(ids)}; rows = [pos[i] for i in doc_ids]
        hit_i = tot_i = hit_e = tot_e = 0
        for qi, q in enumerate(QUERIES):
            g = np.array([grades.get((i, q), 0) for i in doc_ids]); imp = np.array([expl.get((i, q)) == "implicit" for i in doc_ids])
            top = set(np.argsort(-(S[rows, qi] + rng.random(len(rows)) * 1e-9))[:20])
            ri = np.where((g >= 1) & imp)[0]; re_ = np.where((g >= 1) & ~imp)[0]
            hit_i += sum(1 for d in ri if d in top); tot_i += len(ri); hit_e += sum(1 for d in re_ if d in top); tot_e += len(re_)
        pooled[name] = (hit_i, tot_i, hit_e, tot_e)
    baselines = [n for n in order if not n.startswith("ours")]
    best_b = baselines[0]
    db = doc_bootstrap(systems, grades, doc_ids, [a.ref, best_b], rng)
    out = os.path.join(ROOT, "results", "derived", "eval", a.tag); os.makedirs(out, exist_ok=True)
    src = {}
    for k in meta.values():
        src[k["source"]] = src.get(k["source"], 0) + 1
    head = [f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Qrels `{os.path.relpath(a.qrels, ROOT)}` (sources {src}); "
            f"{judged}/{len(doc_ids) * len(QUERIES)} pairs judged, unjudged = not relevant. Scores from `results/raw/scores/{a.collection}/` "
            f"(concept bank {man['bank']}). Metrics averaged over {a.draws} random tie-breaking draws; macro over {len(QUERIES)} queries."]

    L = [f"# E1 overall retrieval ({a.tag})", ""] + head + [""] + table(res, E1_KEYS, order)
    L += ["", f"Tie-break spread (std of macro nDCG@10 over draws): " + ", ".join(f"{n} {np.mean([spread[n][q]['ndcg@10'] for q in QUERIES]):.3f}" for n in order if np.mean([spread[n][q]['ndcg@10'] for q in QUERIES]) > 0.002) + ".", ""]
    L += [f"## Across-topic paired bootstrap vs `{a.ref}` (nDCG@10, 12 queries, 10,000 resamples)", "",
          "| System | diff | 95% lo | 95% hi | P(diff <= 0) | wins / losses |", "|---|---|---|---|---|---|"]
    for n in order:
        if n != a.ref and n in boot:
            b = boot[n]; L.append(f"| {n} | {b['diff']:+.3f} | {b['lo']:+.3f} | {b['hi']:+.3f} | {b['p_le0']:.3f} | {b['wins']} / {b['losses']} |")
    L += ["", f"## Per-query nDCG@10 with document-level bootstrap intervals (`{a.ref}` vs `{best_b}`)", "",
          "| Query | n_rel | " + a.ref + " | " + best_b + " | diff 95% | P(diff <= 0) |", "|---|---|---|---|---|---|"]
    for q in QUERIES:
        nrel = int(sum(1 for i in doc_ids if grades.get((i, q), 0) >= 1))
        L.append(f"| {q} | {nrel} | {res[a.ref][q]['ndcg@10']:.2f} [{db[a.ref][q][0]:.2f}, {db[a.ref][q][1]:.2f}] | "
                 f"{res[best_b][q]['ndcg@10']:.2f} [{db[best_b][q][0]:.2f}, {db[best_b][q][1]:.2f}] | "
                 f"[{db['diff'][q][0]:+.2f}, {db['diff'][q][1]:+.2f}] | {db['diff'][q][2]:.2f} |")
    L += ["", "## Per-query nDCG@10, all systems", "", "| System | " + " | ".join(QUERIES) + " |", "|---|" + "---|" * len(QUERIES)]
    for n in order:
        L.append(f"| {n} | " + " | ".join(f"{res[n][q]['ndcg@10']:.2f}" for q in QUERIES) + " |")
    open(os.path.join(out, "E1.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    n_imp = {q: int(sum(1 for i in doc_ids if grades.get((i, q), 0) >= 1 and expl.get((i, q)) == "implicit")) for q in QUERIES}
    L2 = [f"# E2 explicit versus implicit ({a.tag})", ""] + head + ["",
          "Implicit-relevant per query: " + ", ".join(f"{q} {n_imp[q]}" for q in QUERIES) + ".", "",
          "## Full collection", ""] + table(res, E2_KEYS, order)
    L2 += ["", f"## Blind subset S alone ({len(s_ids)} memes, rankings restricted to S)", ""] + table(res_S, ["ndcg@10"] + E2_KEYS, order)
    L2 += ["", "## Pooled over queries (document level): implicit and explicit relevant pairs found in the top 20", "",
           "| System | implicit found / total | pooled implicit R@20 | explicit found / total | pooled explicit R@20 |", "|---|---|---|---|---|"]
    for n in order:
        hi_, ti, he, te = pooled[n]
        L2.append(f"| {n} | {hi_} / {ti} | {hi_ / max(ti, 1):.3f} | {he} / {te} | {he / max(te, 1):.3f} |")
    for title, bt in (("implicit R@20", boot_impl), ("nDCG@10 on implicit-only qrels", boot_impl_ndcg), ("nDCG@10 on explicit-only qrels", boot_expl_ndcg)):
        L2 += ["", f"## Across-topic paired bootstrap vs `{a.ref}` ({title})", "", "| System | diff | 95% lo | 95% hi | P(diff <= 0) |", "|---|---|---|---|---|"]
        for n in order:
            if n != a.ref and n in bt:
                b = bt[n]; L2.append(f"| {n} | {b['diff']:+.3f} | {b['lo']:+.3f} | {b['hi']:+.3f} | {b['p_le0']:.3f} |")
    open(os.path.join(out, "E2.md"), "w", encoding="utf-8").write("\n".join(L2) + "\n")
    json.dump({"tag": a.tag, "qrels": a.qrels, "per_query": res, "per_query_S": res_S, "topic_bootstrap_ndcg10": boot,
               "topic_bootstrap_implicit_r20": boot_impl, "doc_bootstrap": db, "order": order},
              open(os.path.join(out, "metrics.json"), "w", encoding="utf-8"), indent=1)
    print("\n".join(L[:6 + len(order)]))
    print(f"[eval] -> {out}  ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

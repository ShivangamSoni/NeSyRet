"""Query routing: a paraphrased query is matched to one of the twelve stored queries at inference
time, and that query's formula is run. No training; the retrieval result is the stored formula's.

    python code/eval/query_router.py --paraphrases benchmark/query_paraphrases_dryrun.json [--scores results/raw/scores/mami_test/gold_rules_both.npz]

Encoders (all offline): CLIP L/14 text tower (the pipeline's own), all-MiniLM-L6-v2 and
all-mpnet-base-v2 (sentence encoders, mean pooling), and a TF-IDF lexical baseline.
Targets: the one-line query definition, or the definition plus the guideline card.
Reports routing accuracy, the margin between the best and second-best query, the confusions,
and, with --scores, the nDCG@10 obtained when each paraphrase is answered by the routed
query's scores against the paraphrase's true qrels (oracle routing = the stored table).
Writes results/derived/eval/query_routing<tag>.md.
"""
import argparse
import json
import os
import re
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "external"), os.path.join(ROOT, "code", "rules"), os.path.join(ROOT, "code", "eval")):
    sys.path.insert(0, p)
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from nesy import config  # noqa: E402
config.CLIP_MODEL = "openai/clip-vit-large-patch14"
from induce_rules import QTEXT, QUERIES  # noqa: E402
import induce_rules  # noqa: E402
from qrels import load_qrels  # noqa: E402


def cards():
    """Query card text from the guideline: the '### Qn.' section up to the next heading, examples dropped."""
    txt = open(os.path.join(ROOT, "benchmark", "guideline.md"), encoding="utf-8").read()
    out = {}
    for q in QUERIES:
        m = re.search(rf"^### {q}\. .*?$(.*?)(?=^###? |\Z)", txt, re.S | re.M)
        body = m.group(1) if m else ""
        lines = [l for l in body.splitlines() if l.strip() and not l.strip().startswith("- Examples")]
        out[q] = QTEXT[q] + "\n" + "\n".join(lines)
    return out


def grade2():
    """Definition plus the card's grade-2 criteria only (no 'Not Qx' lines, which name other queries)."""
    txt = open(os.path.join(ROOT, "benchmark", "guideline.md"), encoding="utf-8").read()
    out = {}
    for q in QUERIES:
        m = re.search(rf"^### {q}\. .*?$(.*?)(?=^###? |\Z)", txt, re.S | re.M)
        g2 = [l for l in (m.group(1) if m else "").splitlines() if l.strip().startswith("- **2:**")]
        out[q] = QTEXT[q] + ". " + " ".join(l.replace("- **2:**", "").strip() for l in g2)
    return out


def unit(X):
    X = np.asarray(X, np.float32)
    return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-8)


def enc_clip(texts):
    from nesy.encoders.clip_encoder import encode_texts
    return unit(encode_texts(texts))


def enc_st(name):
    def f(texts):
        import torch
        from transformers import AutoModel, AutoTokenizer
        tok = AutoTokenizer.from_pretrained(name); mod = AutoModel.from_pretrained(name).eval()
        out = []
        with torch.no_grad():
            for i in range(0, len(texts), 32):
                b = tok(texts[i:i + 32], padding=True, truncation=True, max_length=384, return_tensors="pt")
                h = mod(**b).last_hidden_state; m = b["attention_mask"].unsqueeze(-1).float()
                out.append(((h * m).sum(1) / m.sum(1)).numpy())
        return unit(np.concatenate(out))
    return f


class Tfidf:
    def __init__(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words="english")
    def fit_targets(self, targets):
        self.T = self.v.fit_transform(targets)
    def sims(self, texts):
        return (self.v.transform(texts) @ self.T.T).toarray()


ENCODERS = {"clip": enc_clip, "minilm": enc_st("sentence-transformers/all-MiniLM-L6-v2"), "mpnet": enc_st("sentence-transformers/all-mpnet-base-v2")}


def route(sims):
    order = np.argsort(-sims, axis=1)
    top, second = order[:, 0], order[:, 1]
    margin = sims[np.arange(len(sims)), top] - sims[np.arange(len(sims)), second]
    return top, second, margin


class Router:
    """Inference-time router: free-text query -> (stored query id, cosine, margin). mpnet over the definition
    plus the card's grade-2 criteria (the best setting of the dry run); below `min_margin` the route is rejected."""
    # Frozen on 14 Sep 2026: encoder, target text and both thresholds were set on the development sets
    # (query_paraphrases_dryrun.json, query_negatives_dryrun.json) and are not changed for the evaluation sets.
    def __init__(self, encoder="mpnet", target="definition+grade2", min_cosine=0.40, min_margin=0.02):
        self.enc = ENCODERS[encoder]; self.min_cosine = min_cosine; self.min_margin = min_margin
        tgt = {"definition": [QTEXT[q] for q in QUERIES], "definition+grade2": [grade2()[q] for q in QUERIES], "card": [cards()[q] for q in QUERIES]}[target]
        self.T = self.enc(tgt)

    def route(self, text):
        """Reject (query None) when the best cosine is below min_cosine (off-topic: 'cats being lazy' scores 0.20 against
        0.45 for a Q7 paraphrase) or when the best and second-best are within min_margin (ambiguous between two clauses)."""
        e = self.enc([text]); sims = (e @ self.T.T)[0]; o = np.argsort(-sims)
        q, s, margin = QUERIES[o[0]], float(sims[o[0]]), float(sims[o[0]] - sims[o[1]])
        ok = s >= self.min_cosine and margin >= self.min_margin
        return {"query": q if ok else None, "best": q, "runner_up": QUERIES[o[1]], "cosine": s, "margin": margin}


def answer(text, scores_path, k=10, pairs=None):
    """Route a free-text query and return the reported model's top-k memes for the routed query, with the
    stored explanation (fired clauses) when the E5 top-10 pool has it."""
    r = Router().route(text)
    if r["query"] is None:
        return r, []
    z = np.load(scores_path, allow_pickle=False); ids = [str(i) for i in z["ids"]]; S = z["scores"][:, QUERIES.index(r["query"])]
    top = np.argsort(-S, kind="stable")[:k]
    expl = {}
    if pairs and os.path.isfile(pairs):
        for l in open(pairs, encoding="utf-8"):
            p = json.loads(l)
            if p["query"] == r["query"]:
                expl[p["id"]] = p["explanation"]
    return r, [{"rank": n + 1, "id": ids[i], "score": float(S[i]), "explanation": expl.get(ids[i])} for n, i in enumerate(top)]


def calibrate(paraphrases, negatives, encoder="mpnet", target="definition+grade2"):
    """Threshold study on the development sets: cosine of the best match for positives (should route) and negatives
    (should be rejected), and the margin of correctly routed positives. Prints the separation and the thresholds it implies."""
    r = Router(encoder, target, min_cosine=-1, min_margin=-1)
    P = json.load(open(paraphrases, encoding="utf-8")); N = json.load(open(negatives, encoding="utf-8"))
    pos = [(q, t) for q in QUERIES for t in P[q]]
    neg = [(k, t) for k, v in N.items() if not k.startswith("_") for t in v]
    rp = [r.route(t) for _, t in pos]; rn = [r.route(t) for _, t in neg]
    ok = np.array([x["best"] == q for (q, _), x in zip(pos, rp)])
    cp = np.array([x["cosine"] for x in rp]); cn = np.array([x["cosine"] for x in rn]); mp = np.array([x["margin"] for x in rp])
    print(f"[calibrate] positives {len(pos)} (best match right for {ok.sum()}), negatives {len(neg)}")
    print(f"  cosine, positives: min {cp.min():.3f}  5th pct {np.percentile(cp, 5):.3f}  median {np.median(cp):.3f}")
    print(f"  cosine, negatives: max {cn.max():.3f}  95th pct {np.percentile(cn, 95):.3f}  median {np.median(cn):.3f}")
    for k in N:
        if not k.startswith("_"):
            c = [x["cosine"] for (kk, _), x in zip(neg, rn) if kk == k]; print(f"    {k:12s} max cosine {max(c):.3f} (best {[x['best'] for (kk, _), x in zip(neg, rn) if kk == k and x['cosine'] == max(c)][0]})")
    print(f"  margin, correctly routed positives: min {mp[ok].min():.3f}  5th pct {np.percentile(mp[ok], 5):.3f}  median {np.median(mp[ok]):.3f}")
    print(f"  margin, misrouted positives: {sorted(round(float(x), 3) for x in mp[~ok])}")
    mid = (cn.max() + cp.min()) / 2 if cn.max() < cp.min() else None
    print(f"  implied min_cosine: {'midpoint of the gap %.3f' % mid if mid else 'no clean gap; pick by the negatives 95th pct %.3f' % np.percentile(cn, 95)}")
    for mc in (0.25, 0.28, 0.30, 0.32, 0.35):
        for mm in (0.0, 0.01, 0.02):
            acc = np.mean([(x["best"] == q) and x["cosine"] >= mc and x["margin"] >= mm for (q, _), x in zip(pos, rp)])
            rej = np.mean([x["cosine"] < mc or x["margin"] < mm for x in rn])
            print(f"    min_cosine {mc:.2f} min_margin {mm:.2f}: positives routed right {acc:.3f}, negatives rejected {rej:.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default=None, help="inference mode: route this free-text query and print the reported model's top 10 with explanations")
    ap.add_argument("--calibrate", action="store_true", help="threshold study on --paraphrases and --negatives (development sets)")
    ap.add_argument("--negatives", default=os.path.join(ROOT, "benchmark", "query_negatives_dryrun.json"))
    ap.add_argument("--paraphrases", default=os.path.join(ROOT, "benchmark", "query_paraphrases_dryrun.json"))
    ap.add_argument("--scores", default=None, help="N x 12 score file of the reported model; adds the routed-nDCG column")
    ap.add_argument("--qrels", default=os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    ap.add_argument("--tag", default="_dryrun")
    a = ap.parse_args()
    if a.calibrate:
        calibrate(a.paraphrases, a.negatives); return
    if a.query:
        sp = a.scores or os.path.join(ROOT, "results", "raw", "scores", "mami_test", "gold_rules_both.npz")
        r, top = answer(a.query, sp, pairs=os.path.join(ROOT, "results", "derived", "eval", "E5_pairs_gold_both.jsonl"))
        print(f"[router] {a.query!r} -> {r['query'] or 'REJECTED (margin below threshold)'}: best {r['best']} ({QTEXT[r['best']]}), cosine {r['cosine']:.3f}, margin {r['margin']:.3f} over {r['runner_up']}")
        for t in top:
            print(f"  #{t['rank']:2d} {t['id']}  score {t['score']:.3f}")
            for e in (t["explanation"] or ["(explanation only stored for the E5 top-10 pool)"])[:2]:
                print(f"       {e[:160]}")
        return
    P = json.load(open(a.paraphrases, encoding="utf-8"))
    # two formats: dry run = list per query; writer files = {register: text} per query (QUERY_PARAPHRASES.md)
    items = [(q, t, reg) for q in QUERIES for reg, t in (P[q].items() if isinstance(P[q], dict) else [("dev", t) for t in P[q]]) if t]
    truth = np.array([QUERIES.index(q) for q, _, _ in items]); texts = [t for _, t, _ in items]; regs = [r for _, _, r in items]
    targets = {"definition": [QTEXT[q] for q in QUERIES], "definition+grade2": [grade2()[q] for q in QUERIES], "card": [cards()[q] for q in QUERIES]}
    grades = expl = ids = S = None
    if a.scores:
        grades, expl, _ = load_qrels(a.qrels)
        z = np.load(a.scores, allow_pickle=False); ids = [str(i) for i in z["ids"]]; S = z["scores"]

    def ndcg_of(qi_true, qi_routed):
        q = QUERIES[qi_true]
        g = np.array([grades.get((i, q), 0) for i in ids]); imp = np.array([expl.get((i, q)) == "implicit" for i in ids])
        return induce_rules.M.all_metrics(g, S[:, qi_routed], imp)["ndcg@10"]

    L = [f"# Query routing ({a.tag.strip('_')})", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. {len(items)} paraphrases ({len(items) // 12} per query) from `{os.path.relpath(a.paraphrases, ROOT)}`; "
         "each is routed to the stored query with the highest cosine, and that query's formula answers it. Margin = cosine gap between the best and second-best query.", "",
         "| Encoder | Target | Routed correctly | Mean margin | Min margin | Confusions" + (" | nDCG@10 routed | nDCG@10 oracle" if S is not None else "") + " |",
         "|---|---|---|---|---|---" + ("|---|---" if S is not None else "") + "|"]
    detail = []
    for tname, tgt in targets.items():
        cache = {}
        for ename, enc in list(ENCODERS.items()) + [("tfidf", None), ("minilm+mpnet", "ens")]:
            if enc == "ens":
                sims = (cache["minilm"] + cache["mpnet"]) / 2
            elif enc is None:
                tf = Tfidf(); tf.fit_targets(tgt); sims = tf.sims(texts)
            else:
                E = enc(tgt + texts); sims = E[len(tgt):] @ E[:len(tgt)].T
            cache[ename] = sims
            top, second, margin = route(sims)
            ok = top == truth
            conf = [f"{QUERIES[truth[i]]}->{QUERIES[top[i]]} ({texts[i][:40]}...)" for i in range(len(items)) if not ok[i]]
            row = f"| {ename} | {tname} | {ok.sum()}/{len(items)} | {margin.mean():.3f} | {margin.min():.3f} | {'; '.join(conf) if conf else 'none'}"
            if S is not None:
                routed = np.mean([ndcg_of(truth[i], top[i]) for i in range(len(items))]); oracle = np.mean([ndcg_of(truth[i], truth[i]) for i in range(len(items))])
                row += f" | {routed:.3f} | {oracle:.3f}"
            L.append(row + " |")
            detail.append((ename, tname, [(QUERIES[truth[i]], QUERIES[top[i]], QUERIES[second[i]], float(margin[i]), texts[i]) for i in range(len(items))]))
            print(L[-1], flush=True)
    # the frozen router (D-028): thresholds applied, per register, with the negatives
    fr = Router(); rp = [fr.route(t) for t in texts]
    L += ["", f"## Frozen router (mpnet, definition + grade-2 criteria, min cosine {fr.min_cosine}, min margin {fr.min_margin})", "",
          "| Register | n | routed right | rejected | misrouted" + (" | nDCG@10 routed (rejected = 0) | nDCG@10 oracle" if S is not None else "") + " |",
          "|---|---|---|---|---" + ("|---|---" if S is not None else "") + "|"]
    for reg in sorted(set(regs), key=regs.index) + ["all"]:
        idx = [i for i in range(len(items)) if reg == "all" or regs[i] == reg]
        right = sum(rp[i]["query"] == QUERIES[truth[i]] for i in idx); rej = sum(rp[i]["query"] is None for i in idx)
        row = f"| {reg} | {len(idx)} | {right} | {rej} | {len(idx) - right - rej}"
        if S is not None:
            routed = np.mean([ndcg_of(truth[i], QUERIES.index(rp[i]["query"])) if rp[i]["query"] else 0.0 for i in idx]); oracle = np.mean([ndcg_of(truth[i], truth[i]) for i in idx])
            row += f" | {routed:.3f} | {oracle:.3f}"
        L.append(row + " |")
    conf = [f"{QUERIES[truth[i]]}->{rp[i]['query']} ({texts[i][:50]})" for i in range(len(items)) if rp[i]["query"] and rp[i]["query"] != QUERIES[truth[i]]]
    L += ["", "Misrouted: " + ("; ".join(conf) if conf else "none"), "Rejected positives: " + ("; ".join(f"{QUERIES[truth[i]]} ({texts[i][:50]}; cos {rp[i]['cosine']:.2f}, margin {rp[i]['margin']:.3f})" for i in range(len(items)) if rp[i]["query"] is None) or "none")]
    if a.negatives and os.path.isfile(a.negatives):
        Nn = json.load(open(a.negatives, encoding="utf-8"))
        L += ["", f"Negatives (`{os.path.relpath(a.negatives, ROOT)}`): share refused per group", "", "| Group | n | refused | answered (as) |", "|---|---|---|---|"]
        for k, v in Nn.items():
            if k.startswith("_"):
                continue
            rr = [(t, fr.route(t)) for t in v if t]
            ans = [f"{x['best']} ({t[:35]})" for t, x in rr if x["query"]]
            L.append(f"| {k} | {len(rr)} | {sum(1 for _, x in rr if x['query'] is None)} | {'; '.join(ans) if ans else '--'} |")
    for l in L[-25:]:
        print(l)
    L += ["", "## Per paraphrase (mpnet, definition target): true, routed, runner-up, margin", "", "| True | Routed | Runner-up | Margin | Paraphrase |", "|---|---|---|---|---|"]
    for ename, tname, rows in detail:
        if ename == "mpnet" and tname == "definition":
            L += [f"| {t} | {r} | {s} | {m:.3f} | {x} |" for t, r, s, m, x in rows]
    out = os.path.join(ROOT, "results", "derived", "eval", f"query_routing{a.tag}.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print(f"[router] -> {out}")


if __name__ == "__main__":
    main()

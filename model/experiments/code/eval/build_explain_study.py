"""Build the 60-pair explanation study (E5, human half; PLAN E5, roadmap §11).

    python code/eval/build_explain_study.py [--per-query 5] [--seed 0]

From results/derived/eval/E5_pairs.jsonl (the reported rules' top-10 per query) take
--per-query pairs per query at spread ranks (1, 3, 5, 7, 9 by default), blind to relevance,
and render each explanation as the judges will see it: every fired clause, strongest first,
each literal in words ("image shows: kitchen-women-cooking", "text resembles: 'make me a
sandwich'", "and not ..."). Writes benchmark/explain_study/pairs.jsonl and README.md.
The three questions per pair are the roadmap's: identifies the harmful concept; supported
by the image and text; explains why the meme is relevant to the query.
"""
import argparse
import json
import os
import re
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "rules"))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
import dnf  # noqa: E402

QUERIES = [f"Q{i}" for i in range(1, 13)]
OUT = os.path.join(ROOT, "benchmark", "explain_study")


def strength(x, cut, neg, tau=0.1):
    """Per-meme qualifier from the literal's soft satisfaction sigmoid((x - cut) / tau); negated literals use 1 - s."""
    s = 1.0 / (1.0 + np.exp(-(x - cut) / tau))
    s = 1.0 - s if neg else s
    return ("strongly" if s >= 0.95 else "clearly" if s >= 0.75 else "weakly"), float(s)


ATTRS = json.load(open(os.path.join(ROOT, "code", "vlm_predicates", "attributes.json"), encoding="utf-8"))["attributes"]


def words(lit, x):
    feat, cut, neg = dnf.parse(lit)
    name = feat.split('"')[1]
    if name.startswith("attr:"):                     # binary VLM attribute: present if value > cut
        aid = name.split(" ")[0][5:]; present = (x > cut) != neg
        return (f"the model, describing the meme, {'reported' if present else 'did not report'}: {ATTRS.get(aid, aid)}", 1.0 if present == (not neg) else 0.0)
    pred, mod = name.rsplit("@", 1)
    q, s = strength(x, cut, neg)
    side = "the image" if mod == "img" else "the text"
    if re.match(r"Q\d+:", pred):
        body = f"resembles the phrase '{pred.split(':', 1)[1]}'"
    else:
        body = f"matches the concept '{pred}'"
    if neg:
        return f"{side} does not {body.replace('resembles', 'resemble').replace('matches', 'match')} ({q} absent)", s
    return f"{side} {q} {body}", s


def render(expl, xrow, colpos):
    out = []
    for e in expl:                                   # "lit AND lit [w=0.61]"
        m = re.match(r"(.*) \[w=([0-9.]+)\]$", e)
        lits, w = m.group(1).split(" AND "), float(m.group(2))
        rendered = [words(l, float(xrow[colpos[dnf.parse(l)[0]]])) for l in lits]
        out.append({"weight": w, "literals": [r[0] for r in rendered], "satisfaction": [round(r[1], 3) for r in rendered]})
    out.sort(key=lambda c: -c["weight"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-query", type=int, default=5)
    ap.add_argument("--ranks", default="1,3,5,7,9")
    ap.add_argument("--pairs", default="E5_pairs.jsonl", help="pool file under results/derived/eval/ (top-10 lists with rendered explanations)")
    a = ap.parse_args()
    ranks = [int(x) for x in a.ranks.split(",")][: a.per_query]
    pairs = [json.loads(l) for l in open(os.path.join(ROOT, "results", "derived", "eval", a.pairs), encoding="utf-8")]
    by = {(p["query"], p["rank"]): p for p in pairs}
    # per-meme predicate values for the strength qualifiers (the frame the reported rules were scored on)
    from score_systems import collection_inputs, FEAT, TAG, ConceptBank, prompt_columns, bank_columns, load_blind_prompts
    prompts = load_blind_prompts()
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    ids, _, _, V, U, bank_coll, _ = collection_inputs("mami_test", "ocr")
    fb, _ = bank_columns(TAG, bank_coll)
    frame = pd.concat([fb, prompt_columns(bank, U, V, prompts)], axis=1)
    sys.path.insert(0, os.path.join(ROOT, "code", "model"))
    from frames import attr_frame
    A, cov = attr_frame("mami_test", ids); frame = pd.concat([frame, A], axis=1)   # the reported rules read the 612-predicate frame
    X = frame.to_numpy(np.float32); colpos = {c: j for j, c in enumerate(frame.columns)}; rowpos = {i: n for n, i in enumerate(ids)}
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for q in QUERIES:
        for r in ranks:
            p = by[(q, r)]
            rows.append({"order": len(rows), "query": q, "file_name": p["file_name"], "rank": r, "text": p["text"],
                         "clauses": render(p["explanation"], X[rowpos[p["id"]]], colpos), "n_cited": p["n_cited"], "score": p["score"]})
    with open(os.path.join(OUT, "pairs.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write(f"""# Explanation study (E5, human half)

{len(rows)} (query, meme) pairs: for each of the twelve queries, the memes the reported rule model ranked at positions {', '.join(map(str, ranks))}.
Two authors answer three yes/no questions per pair, independently, at http://127.0.0.1:8765/explain (judge ids E1 and E2):

1. Does the explanation correctly identify the harmful concept the query names?
2. Is the explanation supported by what is actually in the image and the text?
3. Does the explanation say why this meme is relevant to this query?

The explanation shown is exactly what the system produces: every clause that fired, strongest first, each condition in words with a qualifier (strongly / clearly / weakly) taken from how far this meme's predicate value sits above the condition's cut.
The relevance grade is never shown; answer about the explanation, not about whether the meme should have been retrieved.
Answers go to `benchmark/explain_study/answers_<judge>.jsonl` (append-only). Analysis: `python code/eval/e5_study.py`.
About an hour per judge. Scheduled 24 September.
""")
    print(f"[explain] {len(rows)} pairs -> {OUT}/pairs.jsonl")


if __name__ == "__main__":
    main()

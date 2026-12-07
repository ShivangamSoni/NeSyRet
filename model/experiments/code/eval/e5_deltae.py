"""E5: explanation faithfulness of a rule model on the MAMI test set (computed half).

    python code/eval/e5_deltae.py [--rules features/rules/gold_rules_both/rules_tuned.json --key goldtrain --features both --tag _gold_both]

For every query, take the top-10 documents of the rule set. An explanation is the set of
clauses that fire under the hard evaluation; its cited concepts are the predicates of the
fired literals. Delta-E = S(q, d) - S'(q, d) where S' is the soft score with the cited
predicates' columns set to zero for that document (zero is the gap-corrected neutral value).
Control: the same number of predicates drawn at random among those not cited (mean of 5
draws). Also reported: the document's rank after the counterfactual (others unchanged), the
share of top-10 documents with no fired clause (an explanation-less result), and the number
of cited predicates. Nothing here reads a relevance label. Writes
results/derived/eval/E5_deltaE.md and E5_pairs.jsonl (the pool for the 60-pair human study).
"""
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
from score_systems import collection_inputs, FEAT, TAG, TAU, QUERIES, ConceptBank, prompt_columns, bank_columns, dnf, load_blind_prompts  # noqa: E402


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", default=os.path.join(FEAT, "rules", "gold_rules_both", "rules_tuned.json"), help="tuned rule set json ({q: [{literals, weight}]}, or {key: {...}})")
    ap.add_argument("--key", default="goldtrain", help="top-level key inside the rules file")
    ap.add_argument("--features", choices=["clip", "both"], default="both")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    t0 = time.time(); rng = np.random.default_rng(0)
    prompts = load_blind_prompts()
    tuned = json.load(open(a.rules, encoding="utf-8"))
    if a.key:
        tuned = tuned[a.key]
    R = {q: [{"literals": cl["literals"], "precision": cl["weight"]} for cl in cls] for q, cls in tuned.items()}
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    ids, txt, cap, V, U, bank_coll, _ = collection_inputs("mami_test", "ocr")
    fb, _ = bank_columns(TAG, bank_coll)
    frame = pd.concat([fb, prompt_columns(bank, U, V, prompts)], axis=1)
    if a.features == "both":
        sys.path.insert(0, os.path.join(ROOT, "code", "model"))
        from frames import attr_frame
        A, cov = attr_frame("mami_test", ids); print(f"[attr] coverage {cov}/{len(ids)}", flush=True)
        frame = pd.concat([frame, A], axis=1)
    S = dnf.soft(R, frame, QUERIES, TAU)
    fired, _ = dnf.hard(R, frame, QUERIES)
    X = frame.to_numpy(np.float32); colpos = {c: j for j, c in enumerate(frame.columns)}

    def soft_row(x_row, q):
        f1 = pd.DataFrame([x_row], columns=frame.columns)
        return float(dnf.soft(R, f1, [q], TAU)[0, 0])

    pairs, per_q = [], {}
    for qi, q in enumerate(QUERIES):
        top = np.argsort(-S[:, qi], kind="stable")[:10]
        rows = []
        for rank, d in enumerate(top, 1):
            fired_cl = [cl for cl in R[q] if all(((X[d, colpos[dnf.parse(l)[0]]] > dnf.parse(l)[1]) != dnf.parse(l)[2]) for l in cl["literals"])]
            cited = sorted({dnf.parse(l)[0] for cl in fired_cl for l in cl["literals"]})
            rec = {"query": q, "rank": rank, "id": ids[d], "file_name": ids[d].split("/", 1)[1], "score": float(S[d, qi]),
                   "n_fired_clauses": len(fired_cl), "n_cited": len(cited), "text": txt[d], "caption": cap[d],
                   "explanation": [" AND ".join(cl["literals"]) + f" [w={cl['precision']:.2f}]" for cl in fired_cl], "cited": cited}
            if cited:
                x = X[d].copy()
                for c in cited:
                    x[colpos[c]] = 0.0
                s_cf = soft_row(x, q)
                rec["deltaE"] = float(S[d, qi] - s_cf)
                rec["rank_after"] = int(1 + (S[:, qi] > s_cf).sum() - (1 if S[d, qi] > s_cf else 0))
                others = [c for c in frame.columns if c not in cited]
                ctrl = []
                for _ in range(5):
                    x2 = X[d].copy()
                    for c in rng.choice(others, len(cited), replace=False):
                        x2[colpos[c]] = 0.0
                    ctrl.append(S[d, qi] - soft_row(x2, q))
                rec["deltaE_random"] = float(np.mean(ctrl))
            rows.append(rec)
        pairs += rows
        de = [r["deltaE"] for r in rows if "deltaE" in r]; dr = [r["deltaE_random"] for r in rows if "deltaE_random" in r]
        per_q[q] = {"n_with_explanation": len(de), "deltaE_mean": float(np.mean(de)) if de else float("nan"),
                    "deltaE_median": float(np.median(de)) if de else float("nan"),
                    "deltaE_random_mean": float(np.mean(dr)) if dr else float("nan"),
                    "share_drop_out_top10": float(np.mean([r["rank_after"] > 10 for r in rows if "rank_after" in r])) if de else float("nan"),
                    "n_cited_mean": float(np.mean([r["n_cited"] for r in rows if r["n_cited"]])) if de else float("nan")}
    out = os.path.join(ROOT, "results", "derived", "eval"); os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"E5_pairs{a.tag}.jsonl"), "w", encoding="utf-8") as fh:
        for r in pairs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    all_de = [r["deltaE"] for r in pairs if "deltaE" in r]; all_dr = [r["deltaE_random"] for r in pairs if "deltaE_random" in r]
    from qrels import load_qrels
    from induce_rules import evaluate
    gg, ge, _ = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    nd = evaluate(S, gg, ge, ids, 0)["macro"]["ndcg@10"]
    L = [f"# E5 explanation faithfulness, computed half ({os.path.relpath(a.rules, ROOT)}{'/' + a.key if a.key else ''}, features {a.features}; this rule set alone scores nDCG@10 {nd:.3f} on qrels v1, stable ties)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. 12 queries x top-10 of the rule set = {len(pairs)} pairs; {len(all_de)} carry a fired clause. "
         "Delta-E = score minus the score with the cited predicates zeroed; control = the same number of uncited predicates zeroed at random (5 draws).", "",
         f"Overall: Delta-E mean {np.mean(all_de):.3f}, median {np.median(all_de):.3f}, share > 0.1: {np.mean(np.array(all_de) > 0.1):.2f}; "
         f"random control mean {np.mean(all_dr):.3f}; documents leaving the top-10 after the counterfactual: {np.mean([r['rank_after'] > 10 for r in pairs if 'rank_after' in r]):.2f}; "
         f"top-10 documents without any fired clause: {sum(1 for r in pairs if not r['cited'])}/{len(pairs)}.", "",
         "| Query | with explanation | cited predicates (mean) | Delta-E mean | median | random control | leave top-10 |", "|---|---|---|---|---|---|---|"]
    for q in QUERIES:
        m = per_q[q]
        L.append(f"| {q} | {m['n_with_explanation']}/10 | {m['n_cited_mean']:.1f} | {m['deltaE_mean']:.3f} | {m['deltaE_median']:.3f} | {m['deltaE_random_mean']:.3f} | {m['share_drop_out_top10']:.2f} |")
    L += ["", f"Pairs with text, caption and rendered explanation: `results/derived/eval/E5_pairs{a.tag}.jsonl` (pool for the 60-pair human study)."]
    open(os.path.join(out, f"E5_deltaE{a.tag}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"[E5] ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

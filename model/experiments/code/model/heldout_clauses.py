"""P3 of the review response: unseen policy clauses. Four queries (Q4, Q7, Q9, Q11; fixed in
notes/review_response_plan.md before any run) are held out of the vocabulary:

  - the concept bank is re-mined with only the other eight queries as mining classes (build_bank.py
    --exclude-queries, tag mami_l14h_k200);
  - the prompt predicates written for the four are dropped;
  - every attribute that either mapper linked (primary or secondary) to one of the four is dropped
    (benchmark/attribute_cards_{W1,W2}.json; the conservative rule of benchmark/ATTRIBUTE_MAPPING.md).

Then, on that vocabulary and with no perception retraining, a formula is induced for each held-out clause from
its human training judgments (the same recipe as the reported model) and scored on the test set; the same is
done for a linear head. Reported per held-out clause: nDCG@10 on the reduced vocabulary against the reported
model's full-vocabulary formula, and a labelled-example curve (50, 100, 250, 500 training memes) for the
held-out clauses on the reduced vocabulary.

    BANK_TAG=mami_l14h_k200 python code/model/heldout_clauses.py

Writes results/derived/eval/heldout_clauses.md and paper/tables/heldout.tex.
"""
import glob
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval")); sys.path.insert(0, os.path.join(ROOT, "code", "model"))
assert os.environ.get("BANK_TAG") == "mami_l14h_k200", "run with BANK_TAG=mami_l14h_k200"
from score_systems import FEAT, TAG, QUERIES, logreg_fit_apply  # noqa: E402
from frames import attr_frame  # noqa: E402
from qrels import load_qrels  # noqa: E402
from induce_rules import load_sample, evaluate  # noqa: E402
from nesy.symbolic import rule_induction as ri  # noqa: E402
from freeze import prompt_columns, bank_columns, clip_arrays, ConceptBank  # noqa: E402
from ablation_variants import load_prompts  # noqa: E402
from gold_systems import gold_train_labels, fit_rules  # noqa: E402

HELD = ["Q4", "Q7", "Q9", "Q11"]
SIZES = [50, 100, 250, 500]


def dropped_attributes():
    files = [f for f in glob.glob(os.path.join(ROOT, "benchmark", "attribute_cards_*.json")) if "template" not in f]
    maps = [json.load(open(f, encoding="utf-8")) for f in files]
    ids = [f"A{i:02d}" for i in range(1, 51)]
    drop = set()
    for k in ids:
        for m in maps:
            links = {m[k]["primary"]} | set(m[k].get("secondary", []))
            if links & set(HELD):
                drop.add(k)
    return sorted(drop), [os.path.basename(f) for f in files]


def main():
    t0 = time.time(); ri.MIN_SUPPORT = 5
    drop, files = dropped_attributes()
    print(f"[heldout] bank {TAG}; attributes dropped {len(drop)}: {drop} (from {files})", flush=True)
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    prompts = {q: v for q, v in load_prompts("blind").items() if q not in HELD}
    # test
    z = np.load(os.path.join(FEAT, "clip-large-p14", "mami_test.npz"), allow_pickle=False); te_ids = [str(i) for i in z["ids"]]
    V_te, U_te = clip_arrays("mami_test", "u_text_norm"); fb_te, cids = bank_columns(TAG, "mami_test"); assert cids == te_ids
    A_te, _ = attr_frame("mami_test", te_ids)
    keep = [c for c in A_te.columns if c.split(":")[2].split(" ")[0] not in drop]
    F_te = pd.concat([fb_te, prompt_columns(bank, U_te, V_te, prompts), A_te[keep]], axis=1)
    # train (induction half)
    sample = load_sample(); tr_ids = [r["id"] for r in sample]; ind_m = np.array([r["half"] == "induction" for r in sample])
    Y_tr = gold_train_labels(tr_ids)
    V_tr, U_tr = clip_arrays("mami_train", "u_text_norm", tr_ids); fb_tr, _ = bank_columns(TAG, "mami_train", tr_ids)
    A_tr, _ = attr_frame("induction", tr_ids)
    F_tr = pd.concat([fb_tr, prompt_columns(bank, U_tr, V_tr, prompts), A_tr[keep]], axis=1)
    assert list(F_tr.columns) == list(F_te.columns)
    print(f"[heldout] reduced vocabulary: {F_te.shape[1]} predicates (full model: 612)", flush=True)
    grades, expl, _ = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    F_cat = pd.concat([F_tr, F_te], axis=0, ignore_index=True); n_tr = len(tr_ids)
    Y_cat = np.concatenate([Y_tr, np.zeros((len(te_ids), 12), int)]); m_cat = np.concatenate([ind_m, np.zeros(len(te_ids), bool)])
    # rules and head on the reduced vocabulary, all twelve queries (held-out ones are the result; the others a check)
    sc, tuned, greedy = fit_rules(F_cat, Y_cat, m_cat); R_red = sc[n_tr:]
    H_red = logreg_fit_apply(F_tr.to_numpy(np.float32)[ind_m], Y_tr[ind_m], F_te.to_numpy(np.float32), C_=1.0)
    full = np.load(os.path.join(ROOT, "results", "raw", "scores", "mami_test", "gold_rules_both.npz"), allow_pickle=False)["scores"]
    head_full = np.load(os.path.join(ROOT, "results", "raw", "scores", "mami_test", "gold_attr_head.npz"), allow_pickle=False)["scores"]
    ev = lambda S: evaluate(S, grades, expl, te_ids, 0)["per_query"]
    e_red, e_head, e_full, e_hfull = ev(R_red), ev(H_red), ev(full), ev(head_full)
    # labelled-example curve for the held-out clauses: subsample induction-half memes (positives kept in proportion)
    rng = np.random.default_rng(0); ind_idx = np.where(ind_m)[0]; curve = {}
    for n in SIZES:
        vals = {q: [] for q in HELD}
        for rep in range(3):
            sub = rng.choice(ind_idx, size=min(n, len(ind_idx)), replace=False)
            m_sub = np.zeros(len(m_cat), bool); m_sub[sub] = True
            try:
                sc_n, _, _ = fit_rules(F_cat, Y_cat, m_sub)
                e = ev(sc_n[n_tr:])
                for q in HELD:
                    vals[q].append(e[q]["ndcg@10"])
            except Exception as ex:
                print(f"  n={n} rep={rep}: {ex}", flush=True)
        curve[n] = {q: (float(np.mean(v)) if v else float("nan")) for q, v in vals.items()}
        print(f"  curve n={n}: " + " ".join(f"{q} {curve[n][q]:.2f}" for q in HELD) + f"  ({(time.time() - t0) / 60:.1f} min)", flush=True)
    # report
    L = [f"# Unseen clauses: Q4, Q7, Q9, Q11 held out of the vocabulary", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Bank `{TAG}` mined with the other eight queries; the four queries' prompt predicates dropped; "
         f"{len(drop)} attributes dropped ({', '.join(drop)}) by the conservative rule over {', '.join(files)}. Reduced vocabulary {F_te.shape[1]} predicates. "
         "Formulas induced from the human training judgments of the held-out clauses on that vocabulary, no perception retraining; nDCG@10 on the human qrels, stable tie-break.", "",
         "| Clause | rules, full vocabulary (reported) | rules, held-out vocabulary | linear head, full | linear head, held-out |", "|---|---|---|---|---|"]
    for q in HELD + [q for q in QUERIES if q not in HELD]:
        tag = "" if q in HELD else " (seen)"
        L.append(f"| {q}{tag} | {e_full[q]['ndcg@10']:.3f} | {e_red[q]['ndcg@10']:.3f} | {e_hfull[q]['ndcg@10']:.3f} | {e_head[q]['ndcg@10']:.3f} |")
    mh = lambda e: float(np.mean([e[q]["ndcg@10"] for q in HELD]))
    L += [f"| held-out mean | {mh(e_full):.3f} | {mh(e_red):.3f} | {mh(e_hfull):.3f} | {mh(e_head):.3f} |", "",
          "## Labelled-example curve on the held-out vocabulary (nDCG@10, mean of 3 subsamples of the induction half)", "",
          "| training memes | " + " | ".join(HELD) + " | mean |", "|---|" + "---|" * (len(HELD) + 1)]
    for n in SIZES:
        L.append(f"| {n} | " + " | ".join(f"{curve[n][q]:.3f}" for q in HELD) + f" | {np.nanmean([curve[n][q] for q in HELD]):.3f} |")
    L.append(f"| 1000 (all) | " + " | ".join(f"{e_red[q]['ndcg@10']:.3f}" for q in HELD) + f" | {mh(e_red):.3f} |")
    out = os.path.join(ROOT, "results", "derived", "eval", "heldout_clauses.md"); open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    T = ["\\begin{tabular}{@{}lcccc@{}}", "\\toprule", "Held-out clause & \\multicolumn{2}{c}{rules} & \\multicolumn{2}{c}{linear head} \\\\ \\cmidrule(lr){2-3} \\cmidrule(lr){4-5}",
         " & full vocab. & held-out vocab. & full vocab. & held-out vocab. \\\\", "\\midrule"]
    for q in HELD:
        T.append(f"{q} & {e_full[q]['ndcg@10']:.3f} & {e_red[q]['ndcg@10']:.3f} & {e_hfull[q]['ndcg@10']:.3f} & {e_head[q]['ndcg@10']:.3f} \\\\")
    T.append(f"mean & {mh(e_full):.3f} & {mh(e_red):.3f} & {mh(e_hfull):.3f} & {mh(e_head):.3f} \\\\")
    T += ["\\midrule", "\\multicolumn{5}{@{}l}{held-out vocabulary, rules, by training memes: " + ", ".join(f"{n}: {np.nanmean([curve[n][q] for q in HELD]):.2f}" for n in SIZES) + f", 1{{,}}000: {mh(e_red):.2f}}} \\\\", "\\bottomrule", "\\end{tabular}"]
    open(os.path.join(ROOT, "paper", "tables", "heldout.tex"), "w", encoding="utf-8").write("\n".join(T) + "\n")
    np.savez(os.path.join(ROOT, "results", "raw", "scores", "mami_test", "heldout_rules.npz"), ids=np.array(te_ids), scores=R_red.astype(np.float32))
    print("\n".join(L)); print(f"[heldout] -> {out} ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

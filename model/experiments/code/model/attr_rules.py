"""Rules over VLM attributes (and CLIP predicates), trained on human judgments.

    python code/model/attr_rules.py --labels goldtrain [--features both|attr] [--apply wbms_ocr,exist]
        the reported model: induced and tuned on the human training judgments, scored on the 1,000 test memes
    python code/model/attr_rules.py --labels gold
        5-fold cross-validation on the judged test memes, out-of-fold scores
    python code/model/attr_rules.py --labels goldfull --apply wbms_ocr,exist
        one model on all 1,000 judged test memes, for transfer only

Recipe: greedy DNF 5x4 (support floor 5), bounded ranking tuning, three seeds whose scores are
averaged (no seed is selected). Writes results/raw/scores/mami_test/attr_rules_<labels>_<features>.npz,
the rule sets under features/rules/attr_<labels>_<features>/, and a short report under
results/derived/eval/attr_rules_<labels>_<features>.md. Requires the attribute files
results/raw/vlm_attr_gemma-4-31b-it_{test,induction}.jsonl.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "eval"))
sys.path.insert(0, os.path.join(ROOT, "code", "model"))
from score_systems import FEAT, TAG, TAU, QUERIES, dnf  # noqa: E402
from frames import clip_frame, attr_frame  # noqa: E402
from qrels import load_qrels  # noqa: E402
from induce_rules import load_sample, evaluate  # noqa: E402
from nesy.symbolic import rule_induction as ri  # noqa: E402
from explore import greedy_dnf, tuned_dnf  # noqa: E402
from freeze import WIDTH, STEPS  # noqa: E402

KEYS = ["ndcg@10", "ndcg@20", "ap", "r@50", "implicit_r@20"]


def clip_frame_coll(coll):
    """CLIP predicate frame for a transfer collection (wbms_ocr, wbms_clean, exist), same columns as the training frame."""
    from freeze import prompt_columns, bank_columns, clip_arrays, ConceptBank, load_blind_prompts
    prompts = load_blind_prompts()
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    src, field = {"wbms_ocr": ("wbms", "u_text_ocr_norm"), "wbms_clean": ("wbms", "u_text_clean_norm"), "exist": ("exist", "u_text_norm")}[coll]
    V, U = clip_arrays(src, field); fb, ids = bank_columns(TAG, coll)
    return pd.concat([fb, prompt_columns(bank, U, V, prompts)], axis=1), ids


def apply_transfer(tuned, a, F_te_cols):
    """Score transfer collections with a tuned rule set; writes results/raw/scores/<coll>/attr_rules_<labels>_<features>.npz."""
    R = {q: [{"literals": cl["literals"], "precision": cl["weight"]} for cl in cls] for q, cls in tuned.items()}
    for coll in [c for c in a.apply.split(",") if c]:
        Fc, cids = clip_frame_coll(coll); Ac, cov = attr_frame({"wbms_ocr": "wbms", "wbms_clean": "wbms"}.get(coll, coll), cids)
        print(f"[attr] {coll} coverage {cov}/{len(cids)}", flush=True)
        Fc = Ac if a.features == "attr" else pd.concat([Fc, Ac], axis=1)
        assert list(Fc.columns) == list(F_te_cols)
        soft = dnf.soft(R, Fc, QUERIES, TAU)
        sd = os.path.join(ROOT, "results", "raw", "scores", coll); os.makedirs(sd, exist_ok=True)
        np.savez(os.path.join(sd, f"attr_rules_{a.labels}_{a.features}.npz"), ids=np.array(cids), scores=soft.astype(np.float32))
        print(f"[attr_rules] scored {coll} -> {sd}", flush=True)


def bounds_for(F, m):
    Xi = F.to_numpy(np.float32)[m]
    return {c: (float(np.quantile(Xi[:, j], 0.02)), float(np.quantile(Xi[:, j], 0.98))) for j, c in enumerate(F.columns)}


def fit_score(F, Y, train_m, seeds):
    """Greedy + bounded tuning; the seeds' scores are averaged. Returns (scores over F rows, tuned rules of the first seed, greedy rules)."""
    ri.MAX_CLAUSES, ri.MAX_LEN = WIDTH
    rules = greedy_dnf(F, Y, train_m)
    ri.MAX_CLAUSES, ri.MAX_LEN = 3, 3
    b = bounds_for(F, train_m)
    runs = []
    for s in seeds:
        sc, tuned = tuned_dnf(rules, F, Y, train_m, tau=TAU, steps=STEPS, seed=s, cut_bounds=b)
        runs.append((sc, tuned))
    return np.mean([sc for sc, _ in runs], 0), runs[0][1], rules


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", choices=["goldtrain", "gold", "goldfull"], required=True,
                    help="goldtrain: the human training judgments (the reported model); gold: 5-fold CV on the judged test memes; "
                         "goldfull: one model on all 1,000 judged test memes (for transfer only)")
    ap.add_argument("--apply", default="", help="comma-separated transfer collections to score with the single model: wbms_ocr,exist")
    ap.add_argument("--features", choices=["attr", "both"], default="both")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    t0 = time.time(); ri.MIN_SUPPORT = 5
    # test frame
    F_te, te_ids = clip_frame("mami_test")
    A_te, cov = attr_frame("mami_test", te_ids); print(f"[attr] test coverage {cov}/{len(te_ids)}", flush=True)
    F_te = A_te if a.features == "attr" else pd.concat([F_te, A_te], axis=1)
    g_grades, g_expl, _ = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))
    Y_te = np.array([[1 if g_grades.get((i, q), 0) >= 1 else 0 for q in QUERIES] for i in te_ids])
    out_scores = np.zeros((len(te_ids), len(QUERIES)), np.float32); rules_out = {}
    tag = f"{a.labels}_{a.features}"
    if a.labels == "goldtrain":
        # human labels on the induction half of the training sample (benchmark/qrels/qrels_train.jsonl); unjudged pairs are 0
        from qrels import train_labels_latest
        sample = load_sample(); tr_ids = [r["id"] for r in sample]
        latest = train_labels_latest()
        print(f"[goldtrain] {len(latest)} judged training pairs; unjudged pairs count as 0", flush=True)
        F_tr, _ = clip_frame("mami_train", tr_ids)
        A_tr, cov = attr_frame("induction", tr_ids); print(f"[attr] induction-half coverage {cov}", flush=True)
        F_tr = A_tr if a.features == "attr" else pd.concat([F_tr, A_tr], axis=1)
        assert list(F_tr.columns) == list(F_te.columns)
        ind_m = np.array([r["half"] == "induction" for r in sample])
        Y_tr = np.array([[1 if latest.get((i, q), 0) >= 1 else 0 for q in QUERIES] for i in tr_ids])
        F_cat = pd.concat([F_tr, F_te], axis=0, ignore_index=True); Y_cat = np.concatenate([Y_tr, np.zeros_like(Y_te)]); m_cat = np.concatenate([ind_m, np.zeros(len(te_ids), bool)])
        sc, tuned, rules = fit_score(F_cat, Y_cat, m_cat, range(3))
        out_scores = sc[len(tr_ids):]; rules_out["goldtrain"] = tuned
        apply_transfer(tuned, a, F_te.columns)
    elif a.labels == "goldfull":
        sc, tuned, rules = fit_score(F_te, Y_te, np.ones(len(te_ids), bool), range(3))
        out_scores = sc[-len(te_ids):]; rules_out[a.labels] = tuned
        apply_transfer(tuned, a, F_te.columns)
    else:
        rng = np.random.default_rng(a.seed); fold = np.zeros(len(te_ids), int)
        pool = {json.loads(l)["file_name"]: json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8")}
        mis = np.array([pool[i.split("/", 1)[1]]["misogynous"] for i in te_ids])
        for mval in (0, 1):
            idx = np.where(mis == mval)[0]; rng.shuffle(idx)
            for k in range(a.folds):
                fold[idx[k::a.folds]] = k
        for k in range(a.folds):
            te = fold == k
            sc, tuned, rules = fit_score(F_te, Y_te, ~te, range(3)); out_scores[te] = sc[te]
            rules_out[f"fold{k}"] = tuned
            print(f"  fold {k} done ({(time.time() - t0) / 60:.1f} min)", flush=True)
    sd = os.path.join(ROOT, "results", "raw", "scores", "mami_test")
    np.savez(os.path.join(sd, f"cv_attr_rules_{tag}.npz" if a.labels == "gold" else f"attr_rules_{tag}.npz"), ids=np.array(te_ids), scores=out_scores)
    rd = os.path.join(FEAT, "rules", f"attr_{tag}"); os.makedirs(rd, exist_ok=True)
    json.dump(rules_out, open(os.path.join(rd, "rules_tuned.json"), "w", encoding="utf-8"), indent=1)
    res = evaluate(out_scores, g_grades, g_expl, te_ids, 0)
    how = {"goldtrain": "single model on the human training judgments, scored on all 1,000 test memes",
           "goldfull": "single model on all 1,000 judged test memes", "gold": f"{a.folds}-fold CV, out-of-fold scores"}[a.labels]
    L = [f"# Attribute-grounded rules ({tag})", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Labels {a.labels}; features {a.features} ({F_te.shape[1]} predicates); {how}. Stable tie-break (evaluate).", "",
         "| " + " | ".join(KEYS) + " |", "|" + "---|" * len(KEYS), "| " + " | ".join(f"{res['macro'][k]:.3f}" for k in KEYS) + " |", "",
         "Per query nDCG@10: " + ", ".join(f"{q} {res['per_query'][q]['ndcg@10']:.2f}" for q in QUERIES)]
    open(os.path.join(ROOT, "results", "derived", "eval", f"attr_rules_{tag}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"[attr_rules] ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

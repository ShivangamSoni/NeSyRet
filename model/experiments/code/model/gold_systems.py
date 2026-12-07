"""The systems of the paper that are trained on the human training judgments (induction half of the
training sample, benchmark/qrels/qrels_train.jsonl, 6,314 pairs), scored on the MAMI test set and,
for the main systems, on the transfer collections.

    python code/model/gold_systems.py [--only name,name] [--apply wbms_ocr,exist]

Systems (all trained on the same training judgments; nothing reads a test label):
    B4s clip_logreg        logistic head over raw CLIP image+text features (C=0.5): the supervised CLIP head
    M2f concept_logreg     logistic head over the 562 CLIP predicates (C=1.0): the concept head
    attr head              logistic head over the 612 predicates (CLIP + attributes): the predicate head
    rules clip             greedy DNF 5x4 + bounded tuning (3 seeds averaged) over the 562 CLIP predicates
    rules both             the same over the 612 predicates (the reported model; same recipe as attr_rules.py --labels goldtrain)
    rules both greedy / hard / unbounded / 3x3 / 8x4      one change each from `rules both`
    rules clip greedy / hard                              the same for the CLIP-predicate rules
    rules both bank_only / prompts_only / random / max_modality / prompts_A / prompts_B / prompts_author
                           the CLIP vocabulary ablations, each with the attributes added
    fusion a=0.8           0.8 * B4s + 0.2 * rules both, min-max scaled
Writes results/raw/scores/<coll>/gold_<slug>.npz, features/rules/gold_<name>/rules_tuned.json for the
two rule models (key "goldtrain"), and results/raw/scores/mami_test/gold_manifest.json.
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
from score_systems import FEAT, TAG, TAU, QUERIES, dnf, logreg_fit_apply, minmax  # noqa: E402
from frames import clip_frame, attr_frame  # noqa: E402
from qrels import load_qrels  # noqa: E402
from induce_rules import load_sample, evaluate  # noqa: E402
from nesy.symbolic import rule_induction as ri  # noqa: E402
from explore import greedy_dnf, tuned_dnf  # noqa: E402
from freeze import WIDTH, STEPS, prompt_columns, bank_columns, clip_arrays, ConceptBank, _unit  # noqa: E402
from attr_rules import clip_frame_coll  # noqa: E402
from ablation_variants import load_prompts, random_columns, max_columns  # noqa: E402

KEYS = ["ndcg@10", "ndcg@20", "ap", "r@50", "implicit_r@20"]
SCORES = os.path.join(ROOT, "results", "raw", "scores")


def slug(name):
    return "gold_" + name.replace(" ", "_").replace("=", "").replace("/", "-")


def gold_train_labels(tr_ids):
    """Human labels on the induction half: blind rows, latest per pair; unjudged pairs are 0."""
    from qrels import train_labels_latest
    latest = train_labels_latest()
    print(f"[gold] {len(latest)} judged training pairs; unjudged pairs are 0", flush=True)
    return np.array([[1 if latest.get((i, q), 0) >= 1 else 0 for q in QUERIES] for i in tr_ids])


def fit_rules(F, Y, train_m, width=WIDTH, bounded=True, seeds=range(3)):
    """Greedy DNF + bounded ranking tuning; three seeds averaged (no selection). Returns (soft scores over F, tuned rules of seed 0, greedy rules)."""
    ri.MAX_CLAUSES, ri.MAX_LEN = width
    rules = greedy_dnf(F, Y, train_m)
    ri.MAX_CLAUSES, ri.MAX_LEN = 3, 3
    b = None
    if bounded:
        Xi = F.to_numpy(np.float32)[train_m]
        b = {c: (float(np.quantile(Xi[:, j], 0.02)), float(np.quantile(Xi[:, j], 0.98))) for j, c in enumerate(F.columns)}
    runs = [tuned_dnf(rules, F, Y, train_m, tau=TAU, steps=STEPS, seed=s, cut_bounds=b) for s in seeds]
    return np.mean([sc for sc, _ in runs], 0), runs[0][1], rules


def as_R(tuned):
    return {q: [{"literals": cl["literals"], "precision": cl["weight"]} for cl in cls] for q, cls in tuned.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="comma-separated system names to (re)compute")
    ap.add_argument("--apply", default="wbms_ocr,exist", help="transfer collections for the main systems")
    a = ap.parse_args()
    t0 = time.time(); ri.MIN_SUPPORT = 5
    # test frames
    F_clip_te, te_ids = clip_frame("mami_test")
    A_te, cov = attr_frame("mami_test", te_ids); print(f"[attr] test coverage {cov}/{len(te_ids)}", flush=True)
    V_te, U_te = clip_arrays("mami_test", "u_text_norm")
    raw_ids = [str(i) for i in np.load(os.path.join(FEAT, "clip-large-p14", "mami_test.npz"), allow_pickle=False)["ids"]]
    assert raw_ids == te_ids
    Xraw_te = np.concatenate([V_te, U_te], 1)
    # training frames (induction half of the 2,000-meme training sample)
    sample = load_sample(); tr_ids = [r["id"] for r in sample]
    ind_m = np.array([r["half"] == "induction" for r in sample])
    Y_tr = gold_train_labels(tr_ids)
    F_clip_tr, _ = clip_frame("mami_train", tr_ids)
    A_tr, cov = attr_frame("induction", tr_ids); print(f"[attr] induction-half coverage {cov}", flush=True)
    V_tr, U_tr = clip_arrays("mami_train", "u_text_norm", tr_ids); Xraw_tr = np.concatenate([V_tr, U_tr], 1)
    assert list(F_clip_tr.columns) == list(F_clip_te.columns) and list(A_tr.columns) == list(A_te.columns)
    F_both_tr, F_both_te = pd.concat([F_clip_tr, A_tr], axis=1), pd.concat([F_clip_te, A_te], axis=1)
    # vocabulary pieces for the E3-style variants
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    fb_tr, _ = bank_columns(TAG, "mami_train", tr_ids); fb_te, _ = bank_columns(TAG, "mami_test")

    def bp(*keys):
        p = load_prompts(*keys)
        return prompt_columns(bank, U_tr, V_tr, p), prompt_columns(bank, U_te, V_te, p)

    pb_tr, pb_te = bp("blind")
    g_grades, g_expl, _ = load_qrels(os.path.join(ROOT, "benchmark", "qrels", "qrels_v1.jsonl"))

    def cat(ftr, fte):
        return pd.concat([ftr, fte], axis=0, ignore_index=True)

    Y_cat = np.concatenate([Y_tr, np.zeros((len(te_ids), len(QUERIES)), int)]); m_cat = np.concatenate([ind_m, np.zeros(len(te_ids), bool)])
    n_tr = len(tr_ids)
    out, rules_saved, transfer_fn = {}, {}, {}

    def want(name):
        return a.only is None or name in a.only.split(",")

    # heads
    if want("B4s clip_logreg"):
        out["B4s clip_logreg"] = logreg_fit_apply(Xraw_tr[ind_m], Y_tr[ind_m], Xraw_te)
        transfer_fn["B4s clip_logreg"] = lambda Fc, Ac, Xr: logreg_fit_apply(Xraw_tr[ind_m], Y_tr[ind_m], Xr)
    if want("M2f concept_logreg"):
        Xc_tr = F_clip_tr.to_numpy(np.float32)
        out["M2f concept_logreg"] = logreg_fit_apply(Xc_tr[ind_m], Y_tr[ind_m], F_clip_te.to_numpy(np.float32), C_=1.0)
        transfer_fn["M2f concept_logreg"] = lambda Fc, Ac, Xr: logreg_fit_apply(Xc_tr[ind_m], Y_tr[ind_m], Fc.to_numpy(np.float32), C_=1.0)
    if want("attr head"):
        Xb_tr = F_both_tr.to_numpy(np.float32)
        out["attr head"] = logreg_fit_apply(Xb_tr[ind_m], Y_tr[ind_m], F_both_te.to_numpy(np.float32), C_=1.0)
        transfer_fn["attr head"] = lambda Fc, Ac, Xr: logreg_fit_apply(Xb_tr[ind_m], Y_tr[ind_m], pd.concat([Fc, Ac], axis=1).to_numpy(np.float32), C_=1.0)
    # rule models
    for base, ftr, fte in (("clip", F_clip_tr, F_clip_te), ("both", F_both_tr, F_both_te)):
        name = f"rules {base}"
        if not (want(name) or want(f"{name} greedy") or want(f"{name} hard") or (base == "both" and a.only is None)):
            continue
        Fc_ = cat(ftr, fte)
        sc, tuned, greedy = fit_rules(Fc_, Y_cat, m_cat)
        out[name] = sc[n_tr:]; rules_saved[name] = {"goldtrain": tuned, "greedy": greedy}
        out[f"{name} greedy"] = dnf.soft(greedy, fte, QUERIES, TAU)
        fired, trig = dnf.hard(as_R(tuned), fte, QUERIES); out[f"{name} hard"] = np.where(fired, trig, 0.0).astype(np.float32)
        R = as_R(tuned)
        transfer_fn[name] = (lambda R_, base_: (lambda Fc, Ac, Xr: dnf.soft(R_, Fc if base_ == "clip" else pd.concat([Fc, Ac], axis=1), QUERIES, TAU)))(R, base)
        print(f"  {name}: test nDCG@10 {evaluate(out[name], g_grades, g_expl, te_ids, 0)['macro']['ndcg@10']:.3f}  ({(time.time() - t0) / 60:.1f} min)", flush=True)
    # one-change variants of the reported model
    variants = {"rules both unbounded": (F_both_tr, F_both_te, WIDTH, False),
                "rules both 3x3": (F_both_tr, F_both_te, (3, 3), True),
                "rules both 8x4": (F_both_tr, F_both_te, (8, 4), True),
                "rules both bank_only": (pd.concat([fb_tr, A_tr], axis=1), pd.concat([fb_te, A_te], axis=1), WIDTH, True),
                "rules both prompts_only": (pd.concat([pb_tr, A_tr], axis=1), pd.concat([pb_te, A_te], axis=1), WIDTH, True)}
    K = fb_tr.shape[1] // 2
    r_tr = random_columns(U_tr, V_tr, bank, K, np.random.default_rng(0)); r_te = random_columns(U_te, V_te, bank, K, np.random.default_rng(0))
    variants["rules both random"] = (pd.concat([r_tr, pb_tr, A_tr], axis=1), pd.concat([r_te, pb_te, A_te], axis=1), WIDTH, True)
    variants["rules both max_modality"] = (pd.concat([max_columns(TAG, "mami_train", tr_ids), pb_tr, A_tr], axis=1), pd.concat([max_columns(TAG, "mami_test"), pb_te, A_te], axis=1), WIDTH, True)
    for k, lab in (("A", "prompts_A"), ("B", "prompts_B"), ("author", "prompts_author")):
        x_tr, x_te = bp(k)
        variants[f"rules both {lab}"] = (pd.concat([fb_tr, x_tr, A_tr], axis=1), pd.concat([fb_te, x_te, A_te], axis=1), WIDTH, True)
    for name, (ftr, fte, width, bounded) in variants.items():
        if not want(name):
            continue
        assert list(ftr.columns) == list(fte.columns)
        sc, _, _ = fit_rules(cat(ftr, fte), Y_cat, m_cat, width=width, bounded=bounded)
        out[name] = sc[n_tr:]
        print(f"  {name}: {ftr.shape[1]} predicates, test nDCG@10 {evaluate(out[name], g_grades, g_expl, te_ids, 0)['macro']['ndcg@10']:.3f}  ({(time.time() - t0) / 60:.1f} min)", flush=True)
    if "B4s clip_logreg" in out and "rules both" in out and want("fusion a=0.8"):
        out["fusion a=0.8"] = 0.8 * minmax(out["B4s clip_logreg"]) + 0.2 * minmax(out["rules both"])
    # transfer collections for the main systems
    for coll in [c for c in a.apply.split(",") if c]:
        Fc, cids = clip_frame_coll(coll); Ac, cov = attr_frame({"wbms_ocr": "wbms", "wbms_clean": "wbms"}.get(coll, coll), cids)
        src, field = {"wbms_ocr": ("wbms", "u_text_ocr_norm"), "wbms_clean": ("wbms", "u_text_clean_norm"), "exist": ("exist", "u_text_norm")}[coll]
        Vc, Uc = clip_arrays(src, field); Xr = np.concatenate([Vc, Uc], 1)
        assert len(Xr) == len(cids)
        sd = os.path.join(SCORES, coll); os.makedirs(sd, exist_ok=True)
        for name, fn in transfer_fn.items():
            np.savez(os.path.join(sd, f"{slug(name)}.npz"), ids=np.array(cids), scores=fn(Fc, Ac, Xr).astype(np.float32))
        print(f"[gold] scored {coll} for {list(transfer_fn)}", flush=True)
    # write
    sd = os.path.join(SCORES, "mami_test"); man_path = os.path.join(sd, "gold_manifest.json")
    man = json.load(open(man_path, encoding="utf-8")) if os.path.isfile(man_path) else {}
    L = ["# Gold-trained systems (induction-half human judgments)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Stable tie-break (evaluate); E1 reports tie-averaged numbers.", "",
         "| System | " + " | ".join(KEYS) + " |", "|---|" + "---|" * len(KEYS)]
    for name, sc in out.items():
        np.savez(os.path.join(sd, f"{slug(name)}.npz"), ids=np.array(te_ids), scores=sc.astype(np.float32))
        res = evaluate(sc, g_grades, g_expl, te_ids, 0)["macro"]
        man[name] = {"file": f"{slug(name)}.npz", **{k: round(float(res[k]), 4) for k in KEYS}, "generated": time.strftime("%Y-%m-%d %H:%M")}
        L.append(f"| {name} | " + " | ".join(f"{res[k]:.3f}" for k in KEYS) + " |")
    for name, rs in rules_saved.items():
        rd = os.path.join(FEAT, "rules", slug(name)); os.makedirs(rd, exist_ok=True)
        json.dump({"goldtrain": rs["goldtrain"]}, open(os.path.join(rd, "rules_tuned.json"), "w", encoding="utf-8"), indent=1)
        json.dump(rs["greedy"], open(os.path.join(rd, "rules_greedy.json"), "w", encoding="utf-8"), indent=1)
    json.dump(man, open(man_path, "w", encoding="utf-8"), indent=1)
    open(os.path.join(ROOT, "results", "derived", "eval", "gold_systems.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"[gold] {len(out)} systems -> {sd}/gold_*.npz ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()

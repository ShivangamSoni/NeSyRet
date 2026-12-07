"""Command line of the model.

    python -m nesyret features  --collection mami_test [--steps captions,clip,attributes] [--backend ollama|api] [--limit N]
    python -m nesyret train     [--out DIR] [--rebuild-bank] [--no-eval]
    python -m nesyret test      [--artifacts DIR] [--draws 20] [--out FILE]
    python -m nesyret infer     --clause Q2 | --query "text"   [--k 10] [--explain]
    python -m nesyret infer     --image PATH --text "..." [--backend ollama|api] [--explain]
    python -m nesyret formula   [--seed 0]

Run from the model/ directory with src/ on the path (pip install -e src, or PYTHONPATH=src).
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

from . import config, data


def _log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- features
def cmd_features(a):
    from . import captions, clip, attributes
    rows = data.attach_text(data.test_collection() if a.collection == "mami_test" else data.train_sample() if a.collection == "mami_train_sample" else data.mami_train_rows())
    if a.limit:
        rows = rows[: a.limit]
    steps = a.steps.split(",")
    if "captions" in steps:
        captions.caption(rows, data.cache_path("captions", a.collection), log=_log)
    if "clip" in steps:
        clip.build_cache(rows, data.load_captions(a.collection), data.cache_path("clip", a.collection), log=_log)
    if "attributes" in steps:
        attributes.extract(rows, data.cache_path("attributes", a.collection), attributes.load_attribute_list(), backend=a.backend, workers=a.workers, log=_log)


# ---------------------------------------------------------------- train
def training_frames(bank, prompt_names, prompt_vecs, attr_list):
    """Frames of the training sample and of the test collection with identical columns, the training mask and labels."""
    from .bank import bank_frame, prompt_frame
    from .attributes import attr_frame
    sample = data.train_sample(); tr_ids = [r["id"] for r in sample]
    calib = np.array([r["half"] == "induction" for r in sample])
    _, V_tr, U_tr = data.load_clip("mami_train", tr_ids); at_tr = data.load_attributes("mami_train")
    _log(f"[train] {len(tr_ids)} sample memes, {int(calib.sum())} in the induction half, {sum(i in at_tr for i in tr_ids)} with attributes")
    Y = data.label_matrix(tr_ids, data.train_labels())
    F_tr = pd.concat([bank_frame(bank, U_tr, V_tr), prompt_frame(bank, U_tr, V_tr, prompt_names, prompt_vecs), attr_frame(tr_ids, at_tr, attr_list)], axis=1)
    te_ids, V_te, U_te = data.load_clip("mami_test"); at_te = data.load_attributes("mami_test")
    F_te = pd.concat([bank_frame(bank, U_te, V_te), prompt_frame(bank, U_te, V_te, prompt_names, prompt_vecs), attr_frame(te_ids, at_te, attr_list)], axis=1)
    assert list(F_tr.columns) == list(F_te.columns)
    return F_tr, calib, Y, tr_ids, F_te, te_ids


def cmd_train(a):
    from .bank import ConceptBank, build_bank, encode_prompts
    from . import induction
    from .attributes import load_attribute_list
    out = os.path.abspath(a.out or config.ARTIFACTS); os.makedirs(out, exist_ok=True); t0 = time.time()
    src = os.path.abspath(config.ARTIFACTS)
    attr_list = load_attribute_list(os.path.join(src, "attributes.json"))
    prompts = json.load(open(os.path.join(src, "prompts.json"), encoding="utf-8"))
    if a.rebuild_bank:
        rows = data.mami_train_rows(); caps = data.load_captions("mami_train"); ids = [r["id"] for r in rows]
        _, V, U = data.load_clip("mami_train", ids); labels = data.train_labels()
        sample_half = {r["id"]: r["half"] for r in data.train_sample()}
        label_sets = []
        for r in rows:
            s = {c for c in config.MINING_CLASSES[:4] if r[c] == 1} | ({"misogynous"} if r["misogynous"] == 1 else set())
            if sample_half.get(r["id"]) == "induction":
                s |= {q for q in config.QUERIES if labels.get((r["id"], q), 0) >= 1}
            label_sets.append(s)
        texts = [r["text_norm"] + " | " + caps.get(r["id"], "") for r in rows]
        bank, phrases = build_bank(texts, label_sets, U, V, log=_log)
        bank.to_files(os.path.join(out, "bank.npz"), os.path.join(out, "bank.json"))
        json.dump(phrases, open(os.path.join(out, "bank_phrases.json"), "w", encoding="utf-8"), indent=1)
    else:
        bank = ConceptBank.from_files(os.path.join(src, "bank.npz"), os.path.join(src, "bank.json"))
        if out != src:
            for fn in ("bank.npz", "bank.json", "bank_phrases.json"):
                if os.path.isfile(os.path.join(src, fn)):
                    import shutil; shutil.copyfile(os.path.join(src, fn), os.path.join(out, fn))
    names, vecs = encode_prompts(prompts)
    np.savez(os.path.join(out, "prompts_clip.npz"), names=np.array(names), vectors=vecs)
    if out != src:
        import shutil
        for fn in ("attributes.json", "prompts.json", "router.json"):
            if os.path.isfile(os.path.join(src, fn)):
                shutil.copyfile(os.path.join(src, fn), os.path.join(out, fn))
    F_tr, calib, Y, tr_ids, F_te, te_ids = training_frames(bank, names, vecs, attr_list)
    _log(f"[train] {F_tr.shape[1]} predicates: {2 * len(bank.names)} concept, {2 * len(names)} prompt, {len(attr_list)} attribute")
    F = pd.concat([F_tr, F_te], axis=0, ignore_index=True)
    Yc = np.concatenate([Y, np.zeros((len(te_ids), len(config.QUERIES)), int)]); m = np.concatenate([calib, np.zeros(len(te_ids), bool)])
    scores, tuned, greedy = induction.fit(F, Yc, m, log=_log)
    for s, t in zip(config.SEEDS, tuned):
        json.dump(t, open(os.path.join(out, f"rules_seed{s}.json"), "w", encoding="utf-8"), indent=1)
    json.dump(greedy, open(os.path.join(out, "rules_greedy.json"), "w", encoding="utf-8"), indent=1)
    meta = {"clip_model": config.CLIP_MODEL, "attribute_model": config.API_MODEL, "tau": config.TAU, "width": list(config.WIDTH), "steps": config.STEPS,
            "seeds": list(config.SEEDS), "min_support": config.MIN_SUPPORT, "cut_bounds": list(config.CUT_BOUNDS), "n_predicates": int(F.shape[1]),
            "n_concepts": len(bank.names), "n_prompts": len(names), "n_attributes": len(attr_list), "training_memes": int(calib.sum()),
            "training_pairs_relevant": int(Y[calib].sum()), "columns": list(F.columns), "trained": time.strftime("%Y-%m-%d %H:%M")}
    test_scores = scores[len(tr_ids):]
    np.savez(os.path.join(out, "scores_mami_test.npz"), ids=np.array(te_ids), scores=test_scores.astype(np.float32))
    if not a.no_eval and os.path.isfile(os.path.join(config.DATASET, "qrels", "qrels_test.jsonl")):
        from .metrics import evaluate
        grades, expl = data.load_qrels(); res = evaluate(test_scores, te_ids, grades, expl)
        meta["test_ndcg10"] = round(res["macro"]["ndcg@10"], 4)
        _log(f"[train] test nDCG@10 {res['macro']['ndcg@10']:.3f}  AP {res['macro']['ap']:.3f}  ({(time.time() - t0) / 60:.1f} min)")
    json.dump(meta, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"), indent=1)
    from .scoring import render
    open(os.path.join(out, "formulas.txt"), "w", encoding="utf-8").write(render(tuned[0]) + "\n")
    _log(f"[train] artefacts -> {out}")


# ---------------------------------------------------------------- test
def cmd_test(a):
    from .scoring import RuleModel
    from .metrics import evaluate
    m = RuleModel(a.artifacts); F, ids = m.frame_for("mami_test"); S = m.score(F)
    grades, expl = data.load_qrels(a.qrels); res = evaluate(S, ids, grades, expl, draws=a.draws)
    keys = ["ndcg@10", "ap", "ndcg@10_implicit_only", "ndcg@10_explicit_only", "implicit_r@20", "r@50"]
    print("| clause | " + " | ".join(keys) + " | relevant |"); print("|---|" + "---|" * (len(keys) + 1))
    for q in config.QUERIES:
        print(f"| {q} | " + " | ".join(f"{res['per_query'][q][k]:.3f}" for k in keys) + f" | {res['per_query'][q]['n_rel']} |")
    print("| macro | " + " | ".join(f"{res['macro'][k]:.3f}" for k in keys) + " | 925 |")
    if a.out:
        json.dump(res, open(a.out, "w", encoding="utf-8"), indent=1); print(f"-> {a.out}")
    np.savez(os.path.join(m.dir, "scores_mami_test.npz"), ids=np.array(ids), scores=S.astype(np.float32))


# ---------------------------------------------------------------- infer
def _print_ranking(m, F, ids, q, k, explain, texts):
    S = m.score(F)[:, config.QUERIES.index(q)]; top = np.argsort(-S, kind="stable")[:k]
    print(f"{q}: {data.query_text()[q]}")
    for n, i in enumerate(top, 1):
        print(f"  #{n:2d} {ids[i]:20s} score {S[i]:.3f}  {texts.get(ids[i], '')[:80]!r}")
        if explain:
            for c in m.explain(F, int(i), q):
                print(f"       clause (w={c['weight']:.2f}): " + "; ".join(c["in_words"]))


def cmd_infer(a):
    from .scoring import RuleModel
    m = RuleModel(a.artifacts)
    if a.image:
        from . import clip, captions, attributes
        from .textnorm import normalize
        text = a.text or ""; row = {"id": "new/" + os.path.basename(a.image), "file_name": os.path.basename(a.image), "path": a.image, "text": text, "text_norm": normalize(text)}
        V = clip.encode_images([a.image], log=_log); U = clip.encode_texts([row["text_norm"]])
        if a.attributes:
            at = json.load(open(a.attributes, encoding="utf-8"))
        else:
            at, raw = attributes.describe(a.image, row["text_norm"], m.attributes, backend=a.backend)
            if at is None:
                raise SystemExit("the attribute model returned no parseable answer:\n" + str(raw)[:500])
        F = m.frame(V, U, {row["id"]: at}, [row["id"]]); S = m.score(F)[0]
        print(f"{row['id']}: attributes present: " + ", ".join(k for k, v in at.items() if v))
        for qi, q in sorted(enumerate(config.QUERIES), key=lambda t: -S[t[0]]):
            fired = m.explain(F, 0, q)
            print(f"  {q} {S[qi]:.3f}  {data.query_text()[q]}" + (f"  [{len(fired)} clause(s) fire]" if fired else ""))
            if a.explain:
                for c in fired:
                    print(f"       clause (w={c['weight']:.2f}): " + "; ".join(c["in_words"]))
        return
    F, ids = m.frame_for("mami_test"); texts = {r["id"]: r.get("text", "") for r in data.attach_text(data.test_collection())}
    if a.query:
        from .router import Router
        r = Router(a.artifacts).route(a.query)
        print(f"query {a.query!r}: best {r['best']} (cosine {r['cosine']:.3f}, margin {r['margin']:.3f} over {r['runner_up']}) -> "
              + (f"routed to {r['query']}" if r["query"] else "REFUSED (below the cosine or margin threshold); no clause covers this query"))
        if r["query"]:
            _print_ranking(m, F, ids, r["query"], a.k, a.explain, texts)
        return
    _print_ranking(m, F, ids, a.clause, a.k, a.explain, texts)


def cmd_formula(a):
    from .scoring import RuleModel
    print(RuleModel(a.artifacts).formula_text(a.seed))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="nesyret", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("features", help="build the caches (captions, CLIP embeddings, attributes) of a collection")
    p.add_argument("--collection", default="mami_test", choices=["mami_test", "mami_train_sample", "mami_train"])
    p.add_argument("--steps", default="captions,clip,attributes"); p.add_argument("--backend", default="ollama", choices=["ollama", "api"])
    p.add_argument("--workers", type=int, default=1); p.add_argument("--limit", type=int, default=None); p.set_defaults(f=cmd_features)
    p = sub.add_parser("train", help="induce and tune the twelve formulas from the training judgments")
    p.add_argument("--out", default=None, help="artefact directory to write (default: the model's artifacts/)")
    p.add_argument("--rebuild-bank", action="store_true", help="re-mine the concept bank from the MAMI training split (needs its csv and caches)")
    p.add_argument("--no-eval", action="store_true"); p.set_defaults(f=cmd_train)
    p = sub.add_parser("test", help="score the test collection and evaluate against the human qrels")
    p.add_argument("--artifacts", default=None); p.add_argument("--qrels", default=None); p.add_argument("--draws", type=int, default=config.DRAWS)
    p.add_argument("--out", default=None); p.set_defaults(f=cmd_test)
    p = sub.add_parser("infer", help="rank the collection for a clause or a free-text query, or score one new meme")
    p.add_argument("--artifacts", default=None); p.add_argument("--clause", default="Q2", choices=config.QUERIES); p.add_argument("--query", default=None)
    p.add_argument("--k", type=int, default=10); p.add_argument("--explain", action="store_true")
    p.add_argument("--image", default=None); p.add_argument("--text", default=None); p.add_argument("--backend", default="ollama", choices=["ollama", "api"])
    p.add_argument("--attributes", default=None, help="a json file with the meme's attribute answers, instead of calling the attribute model")
    p.set_defaults(f=cmd_infer)
    p = sub.add_parser("formula", help="print the trained formulas"); p.add_argument("--artifacts", default=None); p.add_argument("--seed", type=int, default=0); p.set_defaults(f=cmd_formula)
    a = ap.parse_args(argv); a.f(a)


if __name__ == "__main__":
    sys.exit(main())

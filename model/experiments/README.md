# experiments/

Every experiment, baseline, ablation and evaluation of the paper, as a self-contained code base
with its own data layout (it predates the `model/` package and keeps the layout it was run in).

```
experiments/
  code/          feature extraction, concept-bank mining, the rule models, the baselines (BM25, dense,
                 CLIP, supervised heads, category retriever, VLM rerankers), every evaluation script,
                 the reproduction chains, the table and figure generators
  external/      the concept-mining and rule-induction package the code builds on (nesy/), and the
                 places for the dataset distributions (dataset/MAMI, dataset/EXIST, artifacts/manifest.csv for WBMS)
  configs/       feature-extraction configuration
  benchmark/     the queries, guideline, procedure documents, the human qrels (test, training split,
                 sensitivity block), the writers' blind inputs, the explanation-study items, the judging app
  features/      captions, CLIP embeddings of every collection, the mined concept banks and their scores,
                 the prompt predicates, the induced rule sets
  results/       raw model outputs and score matrices of every system, and the evaluation reports
```

`benchmark/README.md` describes the data files. The qrels here are the same as in
`model/dataset/`; the CLIP caches under `features/clip-large-p14/` are the same arrays as
`model/dataset/cache/clip_*.npz`. `features/clip-large-p14/mami_train.npz` (123 MB) is not in git. Copy the
release asset `clip_mami_train.npz` to that path before you run the chains below; the released reports
and `code/eval/appendix_analyses.py` do not need it.

## Requirements

Python 3.12 and `requirements.txt` (numpy, pandas, scipy, scikit-learn, torch, transformers,
sentence-transformers, rank-bm25, matplotlib, requests, Pillow). The VLM baselines and the
attribute extraction need a local Ollama (`gemma4:31b`, `qwen3-vl:8b`) or `GOOGLE_API_KEY`.
The pretrained encoders come from the Hugging Face hub on first use.

The MAMI transcriptions are absent from `benchmark/pool.jsonl`, `train_pool.jsonl` and
`train_sample.jsonl`; after placing MAMI under `external/dataset/MAMI/`, run
`python code/attach_text.py` to restore them. Everything scored in the paper can be recomputed
from the released caches and outputs without the images.

## Reproducing the reported numbers (run from this directory)

1. Scores of every system on the human qrels, the ablations, cascades, bootstrap and transfer
   tables: `bash code/eval/run_gold_chain.sh` (reads `results/raw/scores/`, writes
   `results/derived/eval/v1/` and the reports next to it). One seeded generator draws the twenty
   tie-breaking orders for all systems in sequence, so a rerun with a different set of systems moves
   the systems with many tied scores (the vision-language rankers, BM25) in the second or third
   decimal; systems with continuous scores are unaffected. The released reports are the run behind
   the paper.
2. Tables and figures: `python code/paper/make_tables.py`, `python code/paper/make_figures.py`.
3. Retraining NeSyRet and the heads from the released features and the training
   judgments: `bash code/eval/run_gold_bank_chain.sh` (re-mines the bank with the vendored
   package, then runs `code/model/attr_rules.py` and `code/model/gold_systems.py`).
4. Unseen queries: `code/eval/run_heldout_chain.sh` (bank `mami_l14h_k200`, released).
5. Paraphrased queries: `python code/eval/query_router.py --evaluate`,
   `python code/eval/query_routing_summary.py`; the paraphrased-definition VLM run:
   `code/eval/run_paraphrase_vlm.sh`, `code/eval/paraphrase_vlm_eval.py`.
6. Sensitivity of the qrels to the unjudged pairs: `python code/eval/qrels_sensitivity.py
   --exposure --bound --scenario`; the moderator's budget: `code/eval/moderator_budget.py`;
   the explanation study: `code/eval/e5_deltae.py`, `code/eval/e5_study.py`.
7. The analyses added in the online appendix: the paired comparison of NeSyRet and of the cascade
   with the direct vision-language ranker, the share of a score that the listed clauses carry, and
   the edit of the Q6 formula: `python code/eval/appendix_analyses.py` (CPU only; writes
   `results/derived/eval/appendix_analyses.md`). The counts of the judges' grade disagreements are
   in `results/derived/eval/grade_disagreements.md`.

The transfer evaluations (`code/eval/e4_wbms.py`, `e4_exist.py`) need the WBMS and EXIST
distributions under `external/`; their released reports are `results/derived/eval/E4_*.md`.

## Judges and writers

Relevance judges appear as J1, J2 and J3 (adjudicator); the explanation-study readers as E1
and E2; the two PhD students who wrote the prompt sets as A and B; the two who wrote the query
paraphrases, attribute cards and paraphrased definitions as W1 and W2. Per-judge answer files
and interface logs are not released.

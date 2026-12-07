# dataset/

The test collection, its human judgments, and the feature caches the model reads. Meme
identifiers are `<split>/<file_name>` of the MAMI distribution (SemEval-2022 Task 5), which is
obtained from its organisers and placed here as `MAMI/` (`TRAINING/`, `test/`,
`test_labels.txt`); git ignores its content. EXIST and WBMS, used only by the transfer experiments, go
under `EXIST/` and `WBMS/` the same way.

## Queries and guideline

- `queries.json`: the twelve harm-concept queries (id, text, parent MAMI category, grade criteria),
  frozen before any system was run.
- `guideline.md`: the judging guideline, one card per query with the concept, the three grades,
  boundary cases and the explicit/implicit rule. The router reads the grade-2 criteria from it.

## Collections

- `pool.jsonl`: the 1,000 MAMI test memes with their MAMI labels. The `text` field (the MAMI
  transcription) is left out; the model fills it from `MAMI/test/Test.csv` when needed.
- `train_sample.jsonl`: the 2,000-meme training sample; `half` is `induction` (the memes the
  formulas are induced from) or `tuning`.

## Human judgments (`qrels/`)

One row per (query, meme) pair: `grade` 0, 1 or 2; `explicitness` `explicit`, `implicit` or
null for non-relevant pairs; `judges` who produced the grade (J1, J2 the judges, J3 the
adjudicator).

- `qrels_test.jsonl`: the frozen test qrels, 12,000 rows, 925 relevant, 303 tagged implicit.
  `block` says how a pair was judged (`S`: both judges, adjudicated; `rest_blind`: one judge;
  `audit`: one judge, on the non-misogynous half; null: assigned non-relevant without a
  judgment) and `source` whether the grade is a single judgment, an agreement or an adjudication.
- `qrels_train.jsonl`: the judgments of the training split that the formulas learn from, 6,314
  rows (1,063 relevant), one judge per pair; `half` marks the induction half.
- `qrels_sensitivity.jsonl`: the 734 previously unjudged test pairs judged blind after every run
  (`sample`: `top20`, a pair some system ranks in its top 20, or `uniform`); none was relevant.

## Feature caches (`cache/`)

- `captions_<collection>.jsonl`: BLIP-large caption per meme.
- `clip_<collection>.npz`: CLIP ViT-L/14 embeddings (`ids`, `v` image, `u_text`, `u_text_norm`
  normalised transcription, `u_caption`), with a sidecar json. `clip_mami_train.npz` (123 MB) is too large for
  git; it is attached to the release of the repository (see the top-level README).
- `attributes_<collection>.jsonl`: the fifty attribute answers per meme from the attribute model
  (`status`, `attrs`); `mami_train` covers the induction half of the training sample.

`mami_test` is the test collection; `mami_train` the 10,000 MAMI training memes (captions and
embeddings, needed to re-mine the concept bank) and, for attributes, the induction half.

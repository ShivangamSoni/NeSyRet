# benchmark/

The test collection and the materials around it. Meme identifiers are MAMI file names; the
`split` field says whether a meme is from the MAMI test set (the collection ranked in the paper)
or from its training set (the induction split). Transcriptions are restored with
`code/attach_text.py` (see `../README.md`).

## Queries and guideline

- `queries.json`, `queries.md`: the twelve harm-concept queries with their parent MAMI
  category, frozen before any system was run.
- `guideline.md`: the judging guideline, one card per query with the concept, the three grades,
  boundary cases and the explicit/implicit rule; frozen before judging.
- `JUDGING.md`, `JUDGING_TRAIN.md`: the judging procedure for the test collection and for the
  training split.

## Relevance judgments (`qrels/`)

One row per (query, meme) pair; `grade` is 0, 1 or 2 and `explicitness` is `explicit`,
`implicit` or null for non-relevant pairs.

- `qrels_v1.jsonl`: the frozen test qrels, 12,000 rows. `block` says how a pair was judged
  (`S`: both judges, adjudicated; `rest_blind`: one judge; `audit`: one judge, on candidate pairs of the
  non-misogynous half; null: assigned non-relevant without a judgment), `source` whether the
  grade is a single judgment, an agreement or an adjudication, and `judges` who produced it.
- `qrels_train.jsonl`: the human judgments of the training split that every trained system
  learns from, 6,314 rows, one judge per pair; `half` marks the induction half.
- `qrels_sensitivity.jsonl`: the 734 previously unjudged test pairs judged blind after every run
  (`sample`: `top20`, a pair some system ranks in its top 20, or `uniform`); the plan is
  `assignments/sensitivity.jsonl`.

## Collections

- `pool.jsonl`: the 1,000 MAMI test memes with their MAMI labels.
- `train_pool.jsonl`, `train_sample.jsonl`: the MAMI training memes used for induction.

## Writers' blind inputs

- `prompt_sets/prompts_rewrite_A.json`, `prompts_rewrite_B.json`: the prompt predicates written
  by two PhD students who had seen only the query definitions (`PROMPT_REWRITE_REQUEST.md`); their
  union is the released `features/prompts/predicates_blind_union.json`.
- `query_paraphrases_W1.json`, `query_paraphrases_W2.json`, `query_negatives_*.json`: the
  paraphrased queries and the queries no stored query should answer, written after the router was
  frozen (`QUERY_PARAPHRASES.md`); `*_dryrun.json` are the development sets the router was
  frozen on; `*_template.json` the forms the writers filled.
- `attribute_cards_W1.json`, `attribute_cards_W2.json`: the independent mapping of each of the
  fifty attributes to the query it serves (`ATTRIBUTE_MAPPING.md`), used to hold queries out.
- `paraphrase_pool/`: the 472-meme pool and the analyst-register definitions used for the
  paraphrased-definition run of the vision-language model.

## Explanation study and judging interface

- `explain_study/pairs.jsonl`: the 60 (query, meme, explanation) items shown to the two readers,
  and `README.md` the instructions they received. Individual answer files are not released;
  the analysis is `results/derived/eval/E5_study.md`.
- `judging_app/`: the local judging page (`server.py`, `index.html`, `explain.html`).

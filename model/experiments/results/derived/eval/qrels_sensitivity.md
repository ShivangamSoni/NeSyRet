# Sensitivity of the results to the unjudged pairs

Generated 2026-09-17 14:15. qrels v1: 12000 pairs, 6396 judged directly, 5604 non-misogynous pairs assigned non-relevant.

## Exposure: unjudged pairs among each system's top slots, and the worst-case bound

| System | nDCG@10 | unjudged in top 10 (of 120) | in top 20 (of 240) | in top 50 (of 600) | nDCG@10 if every unjudged pair in its top 10 were relevant |
|---|---|---|---|---|---|
| BM25 | 0.283 | 27 | 82 | 237 | 0.397 |
| Dense text | 0.246 | 28 | 50 | 132 | 0.396 |
| CLIP query-to-image | 0.389 | 27 | 44 | 120 | 0.494 |
| Category retriever | 0.398 | 14 | 27 | 76 | 0.449 |
| Supervised CLIP head | 0.563 | 13 | 20 | 65 | 0.612 |
| Concept head | 0.522 | 13 | 25 | 68 | 0.568 |
| Qwen3-VL 8B | 0.433 | 6 | 24 | 82 | 0.445 |
| Gemma 4 31B (API) | 0.716 | 1 | 2 | 50 | 0.716 |
| Gemma 4 31B (local) | 0.735 | 0 | 9 | 81 | 0.735 |
| Rules, CLIP predicates | 0.450 | 20 | 36 | 96 | 0.538 |
| Rules, attributes + CLIP | 0.799 | 5 | 12 | 57 | 0.822 |

## Scenario: qrels v1 plus the sensitivity judgments

Judged 734/734 planned pairs; relevant 0. Uniform sample: 0/500 relevant (prevalence 0.000; expected relevant among all 5604 unjudged pairs about 0). Top-20 pairs: 0/234 relevant.

| System | nDCG@10, qrels v1 | with the sensitivity judgments | change |
|---|---|---|---|
| BM25 | 0.283 | 0.283 | +0.000 |
| Dense text | 0.246 | 0.246 | +0.000 |
| CLIP query-to-image | 0.389 | 0.389 | +0.000 |
| Category retriever | 0.398 | 0.398 | +0.000 |
| Supervised CLIP head | 0.563 | 0.563 | +0.000 |
| Concept head | 0.522 | 0.522 | +0.000 |
| Qwen3-VL 8B | 0.433 | 0.433 | +0.000 |
| Gemma 4 31B (API) | 0.716 | 0.716 | +0.000 |
| Gemma 4 31B (local) | 0.735 | 0.735 | +0.000 |
| Rules, CLIP predicates | 0.450 | 0.450 | +0.000 |
| Rules, attributes + CLIP | 0.799 | 0.799 | +0.000 |

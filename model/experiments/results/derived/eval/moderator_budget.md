# Moderator budget: what the top B per clause surfaces

Generated 2026-09-14 19:46. Sums over the twelve queries, 20 tie-breaking orders. Totals: relevant 925, grade 2 710, implicit-relevant 303. Non-misogynous = MAMI-negative memes shown (never a hit under the qrels), of which unjudged pairs are the ones assigned non-relevant without a judgment.

## Budget 20 per clause (240 memes read)

| System | relevant found | grade 2 found | implicit found | non-misogynous shown | of which unjudged |
|---|---|---|---|---|---|
| BM25 | 40 (0.04) | 36 | 3 (0.01) | 94 | 82 |
| CLIP query-to-image | 79 (0.09) | 72 | 11 (0.04) | 67 | 44 |
| Supervised CLIP head | 123 (0.13) | 107 | 20 (0.07) | 40 | 20 |
| Gemma 4 31B direct | 166 (0.18) | 154 | 25 (0.08) | 29 | 9 |
| Attribute rules | 171 (0.18) | 148 | 31 (0.10) | 28 | 12 |
| Rules, Gemma re-orders top 20 | 171 (0.18) | 148 | 31 (0.10) | 28 | 12 |
| Rules, Gemma re-orders top 50 | 175 (0.19) | 154 | 30 (0.10) | 27 | 8 |

## Budget 50 per clause (600 memes read)

| System | relevant found | grade 2 found | implicit found | non-misogynous shown | of which unjudged |
|---|---|---|---|---|---|
| BM25 | 71 (0.08) | 59 | 16 (0.05) | 272 | 238 |
| CLIP query-to-image | 167 (0.18) | 147 | 31 (0.10) | 165 | 120 |
| Supervised CLIP head | 260 (0.28) | 228 | 49 (0.16) | 108 | 65 |
| Gemma 4 31B direct | 333 (0.36) | 301 | 57 (0.19) | 113 | 71 |
| Attribute rules | 338 (0.37) | 289 | 77 (0.25) | 102 | 57 |
| Rules, Gemma re-orders top 20 | 338 (0.37) | 289 | 77 (0.25) | 102 | 57 |
| Rules, Gemma re-orders top 50 | 338 (0.37) | 289 | 77 (0.25) | 102 | 57 |

## Budget 100 per clause (1200 memes read)

| System | relevant found | grade 2 found | implicit found | non-misogynous shown | of which unjudged |
|---|---|---|---|---|---|
| BM25 | 122 (0.13) | 97 | 31 (0.10) | 490 | 436 |
| CLIP query-to-image | 282 (0.30) | 240 | 64 (0.21) | 341 | 267 |
| Supervised CLIP head | 433 (0.47) | 359 | 112 (0.37) | 248 | 168 |
| Gemma 4 31B direct | 486 (0.53) | 424 | 110 (0.36) | 341 | 265 |
| Attribute rules | 503 (0.54) | 433 | 121 (0.40) | 249 | 166 |
| Rules, Gemma re-orders top 20 | 503 (0.54) | 433 | 121 (0.40) | 249 | 166 |
| Rules, Gemma re-orders top 50 | 503 (0.54) | 433 | 121 (0.40) | 249 | 166 |

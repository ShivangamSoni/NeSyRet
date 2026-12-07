# Two-stage cascades (v1)

Generated 2026-09-14 10:42. First stage ranks the collection; the VLM re-orders the first stage's top K; K is swept on the test qrels, so the curve is reported and no K is chosen. Cost column = VLM calls per query (36 s each locally for Gemma 4 31B with thinking off).

## Reranker: Gemma 4 31B (alone: nDCG@10 0.726, AP 0.555, implicit R@20 0.139; 1,000 calls per query)

| First stage | alone | top-10 | top-20 | top-50 | top-100 | top-200 |
|---|---|---|---|---|---|---|
| gold M2f concept_logreg | 0.522 | 0.608 | 0.674 | 0.760 | 0.784 | 0.794 |
| gold B4s clip_logreg | 0.563 | 0.592 | 0.667 | 0.710 | 0.721 | 0.764 |
| gold rules clip | 0.450 | 0.537 | 0.667 | 0.714 | 0.743 | 0.775 |
| gold rules both | 0.799 | 0.807 | 0.850 | 0.850 | 0.843 | 0.839 |
| B3 clip_img | 0.389 | 0.421 | 0.578 | 0.671 | 0.743 | 0.758 |
| B1 bm25_text+cap | 0.283 | 0.312 | 0.371 | 0.436 | 0.537 | 0.624 |

AP:

| First stage | alone | top-10 | top-20 | top-50 | top-100 | top-200 |
|---|---|---|---|---|---|---|
| gold M2f concept_logreg | 0.373 | 0.392 | 0.405 | 0.447 | 0.494 | 0.549 |
| gold B4s clip_logreg | 0.390 | 0.401 | 0.412 | 0.439 | 0.480 | 0.538 |
| gold rules clip | 0.347 | 0.366 | 0.383 | 0.421 | 0.463 | 0.524 |
| gold rules both | 0.548 | 0.553 | 0.565 | 0.574 | 0.590 | 0.610 |
| B3 clip_img | 0.245 | 0.247 | 0.264 | 0.300 | 0.351 | 0.401 |
| B1 bm25_text+cap | 0.116 | 0.118 | 0.123 | 0.131 | 0.155 | 0.192 |

Implicit R@20:

| First stage | alone | top-10 | top-20 | top-50 | top-100 | top-200 |
|---|---|---|---|---|---|---|
| gold M2f concept_logreg | 0.045 | 0.045 | 0.045 | 0.055 | 0.064 | 0.128 |
| gold B4s clip_logreg | 0.050 | 0.050 | 0.050 | 0.055 | 0.095 | 0.133 |
| gold rules clip | 0.037 | 0.037 | 0.037 | 0.077 | 0.090 | 0.132 |
| gold rules both | 0.155 | 0.155 | 0.155 | 0.161 | 0.153 | 0.171 |
| B3 clip_img | 0.031 | 0.031 | 0.031 | 0.047 | 0.054 | 0.092 |
| B1 bm25_text+cap | 0.007 | 0.007 | 0.007 | 0.021 | 0.035 | 0.067 |

## Reranker: Qwen3-VL 8B (alone: nDCG@10 0.426, AP 0.329, implicit R@20 0.051; 1,000 calls per query)

| First stage | alone | top-10 | top-20 | top-50 | top-100 | top-200 |
|---|---|---|---|---|---|---|
| gold M2f concept_logreg | 0.522 | 0.589 | 0.633 | 0.664 | 0.632 | 0.643 |
| gold B4s clip_logreg | 0.563 | 0.604 | 0.654 | 0.684 | 0.647 | 0.674 |
| gold rules clip | 0.450 | 0.526 | 0.579 | 0.598 | 0.611 | 0.634 |
| gold rules both | 0.799 | 0.810 | 0.801 | 0.778 | 0.758 | 0.736 |
| B3 clip_img | 0.389 | 0.410 | 0.493 | 0.558 | 0.546 | 0.560 |
| B1 bm25_text+cap | 0.283 | 0.289 | 0.329 | 0.355 | 0.428 | 0.428 |

AP:

| First stage | alone | top-10 | top-20 | top-50 | top-100 | top-200 |
|---|---|---|---|---|---|---|
| gold M2f concept_logreg | 0.373 | 0.389 | 0.397 | 0.416 | 0.422 | 0.428 |
| gold B4s clip_logreg | 0.390 | 0.399 | 0.407 | 0.419 | 0.420 | 0.430 |
| gold rules clip | 0.347 | 0.362 | 0.367 | 0.381 | 0.397 | 0.414 |
| gold rules both | 0.548 | 0.554 | 0.553 | 0.548 | 0.530 | 0.506 |
| B3 clip_img | 0.245 | 0.247 | 0.256 | 0.275 | 0.291 | 0.318 |
| B1 bm25_text+cap | 0.116 | 0.116 | 0.120 | 0.124 | 0.144 | 0.158 |

Implicit R@20:

| First stage | alone | top-10 | top-20 | top-50 | top-100 | top-200 |
|---|---|---|---|---|---|---|
| gold M2f concept_logreg | 0.045 | 0.045 | 0.045 | 0.040 | 0.050 | 0.042 |
| gold B4s clip_logreg | 0.050 | 0.050 | 0.050 | 0.034 | 0.052 | 0.043 |
| gold rules clip | 0.037 | 0.037 | 0.037 | 0.056 | 0.060 | 0.049 |
| gold rules both | 0.155 | 0.155 | 0.155 | 0.149 | 0.088 | 0.080 |
| B3 clip_img | 0.031 | 0.031 | 0.031 | 0.019 | 0.037 | 0.053 |
| B1 bm25_text+cap | 0.007 | 0.007 | 0.007 | 0.016 | 0.031 | 0.052 |


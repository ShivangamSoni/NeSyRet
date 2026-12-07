# E4 cross-dataset generalization on WBMS (label-derived relevance)

Generated 2026-09-14 10:42. 2118 memes (12 manifest rows without an image dropped); relevant per query Kitchen 1065, Leadership+Working 854, Leadership only 534, Working only 320, Shopping (partial) 199. OCR-empty memes 438. Every system sees normalised EasyOCR text + BLIP caption; no system is retuned; supervised rows carry their MAMI training. Ties averaged over 20 draws.

Relevance is binary and category-shaped, so this is a coarse test: Q2 and Q6 are the queries whose concept coincides with a WBMS category; Q7 (gold-digging) only partly matches Shopping. The numbers say whether a method transfers, not how well it ranks fine distinctions.

## nDCG@10, OCR-only text

| System | Q2 Kitchen | Q6 Leadership+Working | Q6 Leadership only | Q6 Working only | Q7 Shopping (partial) | mean (Q2, Q6 L+W, Q7) |
|---|---|---|---|---|---|---|
| B2 dense_text+cap | 0.905 | 0.801 | 0.376 | 0.425 | 0.000 | 0.569 |
| B3 clip_img | 0.637 | 0.687 | 0.499 | 0.188 | 0.220 | 0.515 |
| gold B4s clip_logreg | 1.000 | 0.420 | 0.290 | 0.130 | 0.073 | 0.498 |
| gold rules clip | 1.000 | 0.412 | 0.202 | 0.209 | 0.069 | 0.494 |
| B3 clip_sum | 0.522 | 0.652 | 0.514 | 0.139 | 0.073 | 0.416 |
| gold rules both | 1.000 | 0.136 | 0.136 | 0.000 | 0.078 | 0.405 |
| gold M2f concept_logreg | 1.000 | 0.064 | 0.064 | 0.000 | 0.095 | 0.386 |
| gold attr head | 1.000 | 0.069 | 0.000 | 0.069 | 0.066 | 0.379 |
| B1 bm25_text+cap | 0.069 | 0.922 | 0.858 | 0.064 | 0.073 | 0.355 |
| B3 clip_txt | 0.227 | 0.791 | 0.588 | 0.202 | 0.000 | 0.339 |
| B7 category | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.333 |
| B1 bm25_text | 0.249 | 0.637 | 0.542 | 0.095 | 0.078 | 0.322 |

## AP, OCR-only text

| System | Q2 Kitchen | Q6 Leadership+Working | Q6 Leadership only | Q6 Working only | Q7 Shopping (partial) | mean (Q2, Q6 L+W, Q7) |
|---|---|---|---|---|---|---|
| B2 dense_text+cap | 0.758 | 0.379 | 0.243 | 0.141 | 0.073 | 0.404 |
| B3 clip_img | 0.618 | 0.481 | 0.308 | 0.177 | 0.085 | 0.395 |
| gold B4s clip_logreg | 0.902 | 0.399 | 0.260 | 0.142 | 0.084 | 0.461 |
| gold rules clip | 0.909 | 0.380 | 0.243 | 0.139 | 0.082 | 0.457 |
| B3 clip_sum | 0.494 | 0.507 | 0.326 | 0.187 | 0.085 | 0.362 |
| gold rules both | 0.928 | 0.346 | 0.222 | 0.127 | 0.079 | 0.451 |
| gold M2f concept_logreg | 0.893 | 0.346 | 0.215 | 0.132 | 0.080 | 0.440 |
| gold attr head | 0.908 | 0.355 | 0.226 | 0.131 | 0.090 | 0.451 |
| B1 bm25_text+cap | 0.572 | 0.403 | 0.280 | 0.134 | 0.081 | 0.352 |
| B3 clip_txt | 0.452 | 0.485 | 0.301 | 0.186 | 0.087 | 0.341 |
| B7 category | 0.782 | 0.282 | 0.171 | 0.113 | 0.069 | 0.378 |
| B1 bm25_text | 0.598 | 0.371 | 0.250 | 0.129 | 0.081 | 0.350 |

## Recall at 100 of the OCR-empty relevant memes (explicitness proxy), full ranking

| System | Q2 Kitchen | Q6 Leadership+Working | Q6 Leadership only | Q6 Working only | Q7 Shopping (partial) | mean (Q2, Q6 L+W, Q7) |
|---|---|---|---|---|---|---|
| B2 dense_text+cap | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B3 clip_img | 0.049 | 0.058 | 0.083 | 0.017 | 0.050 | 0.052 |
| gold B4s clip_logreg | 0.000 | 0.007 | 0.006 | 0.009 | 0.000 | 0.002 |
| gold rules clip | 0.000 | 0.003 | 0.006 | 0.000 | 0.050 | 0.018 |
| B3 clip_sum | 0.107 | 0.092 | 0.117 | 0.052 | 0.075 | 0.091 |
| gold rules both | 0.000 | 0.010 | 0.017 | 0.000 | 0.000 | 0.003 |
| gold M2f concept_logreg | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| gold attr head | 0.000 | 0.007 | 0.011 | 0.000 | 0.000 | 0.002 |
| B1 bm25_text+cap | 0.039 | 0.041 | 0.050 | 0.026 | 0.069 | 0.049 |
| B3 clip_txt | 0.045 | 0.000 | 0.000 | 0.000 | 0.000 | 0.015 |
| B7 category | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B1 bm25_text | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Recall at 100 of the OCR-present relevant memes, full ranking

| System | Q2 Kitchen | Q6 Leadership+Working | Q6 Leadership only | Q6 Working only | Q7 Shopping (partial) | mean (Q2, Q6 L+W, Q7) |
|---|---|---|---|---|---|---|
| B2 dense_text+cap | 0.090 | 0.075 | 0.085 | 0.059 | 0.013 | 0.059 |
| B3 clip_img | 0.061 | 0.082 | 0.071 | 0.102 | 0.025 | 0.056 |
| gold B4s clip_logreg | 0.104 | 0.041 | 0.045 | 0.034 | 0.031 | 0.059 |
| gold rules clip | 0.104 | 0.041 | 0.031 | 0.059 | 0.031 | 0.059 |
| B3 clip_sum | 0.049 | 0.047 | 0.051 | 0.039 | 0.031 | 0.042 |
| gold rules both | 0.104 | 0.061 | 0.045 | 0.088 | 0.025 | 0.063 |
| gold M2f concept_logreg | 0.104 | 0.045 | 0.040 | 0.054 | 0.019 | 0.056 |
| gold attr head | 0.104 | 0.039 | 0.040 | 0.039 | 0.050 | 0.065 |
| B1 bm25_text+cap | 0.056 | 0.079 | 0.093 | 0.054 | 0.031 | 0.055 |
| B3 clip_txt | 0.054 | 0.055 | 0.056 | 0.054 | 0.044 | 0.051 |
| B7 category | 0.099 | 0.007 | 0.006 | 0.010 | 0.006 | 0.037 |
| B1 bm25_text | 0.075 | 0.079 | 0.093 | 0.054 | 0.025 | 0.059 |

## nDCG@10 within the OCR-empty sub-collection (438 memes, ranked alone)

| System | Q2 Kitchen | Q6 Leadership+Working | Q6 Leadership only | Q6 Working only | Q7 Shopping (partial) | mean (Q2, Q6 L+W, Q7) |
|---|---|---|---|---|---|---|
| B2 dense_text+cap | 0.870 | 1.000 | 0.759 | 0.243 | 0.000 | 0.623 |
| B3 clip_img | 0.467 | 1.000 | 0.861 | 0.139 | 0.330 | 0.599 |
| gold B4s clip_logreg | 1.000 | 0.842 | 0.558 | 0.284 | 0.217 | 0.686 |
| gold rules clip | 1.000 | 1.000 | 0.857 | 0.143 | 0.415 | 0.805 |
| B3 clip_sum | 0.467 | 1.000 | 0.861 | 0.139 | 0.330 | 0.599 |
| gold rules both | 1.000 | 0.931 | 0.852 | 0.078 | 0.437 | 0.789 |
| gold M2f concept_logreg | 1.000 | 0.735 | 0.515 | 0.220 | 0.247 | 0.661 |
| gold attr head | 1.000 | 0.890 | 0.890 | 0.000 | 0.290 | 0.726 |
| B1 bm25_text+cap | 0.130 | 0.861 | 0.621 | 0.230 | 0.000 | 0.330 |
| B3 clip_txt | 0.156 | 0.778 | 0.675 | 0.136 | 0.084 | 0.339 |
| B7 category | 0.467 | 0.385 | 0.224 | 0.161 | 0.148 | 0.333 |
| B1 bm25_text | 0.255 | 0.638 | 0.412 | 0.342 | 0.053 | 0.315 |

## nDCG@10 within the OCR-present sub-collection (1680 memes, ranked alone)

| System | Q2 Kitchen | Q6 Leadership+Working | Q6 Leadership only | Q6 Working only | Q7 Shopping (partial) | mean (Q2, Q6 L+W, Q7) |
|---|---|---|---|---|---|---|
| B2 dense_text+cap | 0.905 | 0.801 | 0.376 | 0.425 | 0.000 | 0.569 |
| B3 clip_img | 0.668 | 0.684 | 0.496 | 0.188 | 0.000 | 0.451 |
| gold B4s clip_logreg | 1.000 | 0.420 | 0.290 | 0.130 | 0.073 | 0.498 |
| gold rules clip | 1.000 | 0.412 | 0.202 | 0.209 | 0.069 | 0.494 |
| B3 clip_sum | 0.522 | 0.652 | 0.514 | 0.139 | 0.000 | 0.391 |
| gold rules both | 1.000 | 0.136 | 0.136 | 0.000 | 0.078 | 0.405 |
| gold M2f concept_logreg | 1.000 | 0.064 | 0.064 | 0.000 | 0.095 | 0.386 |
| gold attr head | 1.000 | 0.069 | 0.000 | 0.069 | 0.066 | 0.379 |
| B1 bm25_text+cap | 0.069 | 0.922 | 0.858 | 0.064 | 0.095 | 0.362 |
| B3 clip_txt | 0.227 | 0.791 | 0.588 | 0.202 | 0.000 | 0.339 |
| B7 category | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.333 |
| B1 bm25_text | 0.249 | 0.637 | 0.542 | 0.095 | 0.078 | 0.322 |

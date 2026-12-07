# E4b third collection: EXIST 2024 memes (vote-derived graded relevance)

Generated 2026-09-14 10:42. 2010 English memes, six annotators each. Grade 2 = 4+ annotators assign a category under the query's concept, grade 1 = 2 or 3, else 0. Relevant (grade 2) per column: Q8 ideological 534 (137), Q3 objectification 597 (164), Q12 objectification 597 (164), Q10 violence 466 (120), stereotype family (max) 641 (134), Q1 stereotyping 641 (134), Q2 stereotyping 641 (134), Q4 stereotyping 641 (134), Q6 stereotyping 641 (134), Q7 stereotyping 641 (134), Q11 stereotyping 641 (134). Text = organisers' transcription + BLIP caption for every system; no retuning. The 'mean of 4 categories' uses Q8, Q3, Q10 and the stereotype family. Six stereotype queries share one category, so their individual columns measure a super-set of each concept.

## nDCG@10 (graded)

| System | Q8 ideological | Q3 objectification | Q12 objectification | Q10 violence | stereotype family (max) | Q1 stereotyping | Q2 stereotyping | Q4 stereotyping | Q6 stereotyping | Q7 stereotyping | Q11 stereotyping | mean of 4 categories |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gold rules both | 0.953 | 0.886 | 0.620 | 0.655 | 0.487 | 0.487 | 0.796 | 0.661 | 0.588 | 0.336 | 0.430 | 0.745 |
| gold attr head | 0.963 | 0.819 | 0.680 | 0.564 | 0.579 | 0.571 | 0.620 | 0.727 | 0.355 | 0.493 | 0.633 | 0.731 |
| gold M2f concept_logreg | 0.926 | 0.650 | 0.764 | 0.534 | 0.768 | 0.626 | 0.695 | 0.640 | 0.409 | 0.307 | 0.509 | 0.719 |
| gold B4s clip_logreg | 0.918 | 0.689 | 0.559 | 0.626 | 0.582 | 0.579 | 0.741 | 0.658 | 0.418 | 0.304 | 0.599 | 0.704 |
| B3 clip_img | 0.688 | 0.799 | 0.339 | 0.224 | 0.646 | 0.384 | 0.481 | 0.200 | 0.398 | 0.379 | 0.669 | 0.589 |
| gold rules clip | 0.839 | 0.633 | 0.730 | 0.293 | 0.470 | 0.717 | 0.724 | 0.470 | 0.627 | 0.518 | 0.507 | 0.559 |
| B3 clip_sum | 0.884 | 0.540 | 0.047 | 0.039 | 0.599 | 0.433 | 0.568 | 0.154 | 0.583 | 0.442 | 0.465 | 0.515 |
| B2 dense_text+cap | 0.728 | 0.455 | 0.098 | 0.294 | 0.520 | 0.445 | 0.374 | 0.323 | 0.372 | 0.512 | 0.520 | 0.499 |
| B7 category | 0.497 | 0.591 | 0.591 | 0.372 | 0.515 | 0.484 | 0.484 | 0.515 | 0.484 | 0.484 | 0.484 | 0.494 |
| B1 bm25_text+cap | 0.762 | 0.371 | 0.130 | 0.068 | 0.382 | 0.261 | 0.403 | 0.167 | 0.248 | 0.256 | 0.115 | 0.396 |
| B1 bm25_text | 0.789 | 0.345 | 0.155 | 0.035 | 0.380 | 0.333 | 0.404 | 0.132 | 0.226 | 0.220 | 0.257 | 0.387 |
| B3 clip_txt | 0.807 | 0.180 | 0.000 | 0.111 | 0.354 | 0.355 | 0.400 | 0.103 | 0.251 | 0.289 | 0.297 | 0.363 |

## AP (grade >= 1)

| System | Q8 ideological | Q3 objectification | Q12 objectification | Q10 violence | stereotype family (max) | Q1 stereotyping | Q2 stereotyping | Q4 stereotyping | Q6 stereotyping | Q7 stereotyping | Q11 stereotyping | mean of 4 categories |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gold rules both | 0.692 | 0.630 | 0.620 | 0.393 | 0.538 | 0.497 | 0.448 | 0.465 | 0.428 | 0.458 | 0.509 | 0.563 |
| gold attr head | 0.656 | 0.623 | 0.600 | 0.362 | 0.579 | 0.477 | 0.486 | 0.473 | 0.411 | 0.408 | 0.508 | 0.555 |
| gold M2f concept_logreg | 0.654 | 0.600 | 0.574 | 0.353 | 0.505 | 0.466 | 0.434 | 0.456 | 0.410 | 0.408 | 0.459 | 0.528 |
| gold B4s clip_logreg | 0.678 | 0.589 | 0.568 | 0.325 | 0.497 | 0.431 | 0.455 | 0.455 | 0.404 | 0.410 | 0.469 | 0.522 |
| B3 clip_img | 0.589 | 0.463 | 0.341 | 0.256 | 0.485 | 0.461 | 0.440 | 0.411 | 0.438 | 0.486 | 0.454 | 0.448 |
| gold rules clip | 0.665 | 0.582 | 0.576 | 0.300 | 0.458 | 0.507 | 0.496 | 0.447 | 0.433 | 0.444 | 0.460 | 0.501 |
| B3 clip_sum | 0.532 | 0.339 | 0.294 | 0.231 | 0.413 | 0.402 | 0.393 | 0.376 | 0.397 | 0.410 | 0.399 | 0.379 |
| B2 dense_text+cap | 0.614 | 0.342 | 0.289 | 0.261 | 0.444 | 0.425 | 0.433 | 0.398 | 0.425 | 0.445 | 0.436 | 0.415 |
| B7 category | 0.557 | 0.628 | 0.628 | 0.349 | 0.474 | 0.483 | 0.483 | 0.474 | 0.483 | 0.483 | 0.483 | 0.502 |
| B1 bm25_text+cap | 0.434 | 0.276 | 0.264 | 0.247 | 0.392 | 0.358 | 0.391 | 0.357 | 0.359 | 0.364 | 0.356 | 0.338 |
| B1 bm25_text | 0.443 | 0.280 | 0.260 | 0.248 | 0.386 | 0.353 | 0.388 | 0.350 | 0.349 | 0.358 | 0.351 | 0.339 |
| B3 clip_txt | 0.470 | 0.298 | 0.280 | 0.226 | 0.371 | 0.368 | 0.365 | 0.352 | 0.363 | 0.373 | 0.363 | 0.341 |

## Recall at 100

| System | Q8 ideological | Q3 objectification | Q12 objectification | Q10 violence | stereotype family (max) | Q1 stereotyping | Q2 stereotyping | Q4 stereotyping | Q6 stereotyping | Q7 stereotyping | Q11 stereotyping | mean of 4 categories |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gold rules both | 0.170 | 0.147 | 0.151 | 0.137 | 0.111 | 0.109 | 0.094 | 0.095 | 0.076 | 0.087 | 0.100 | 0.141 |
| gold attr head | 0.170 | 0.139 | 0.146 | 0.116 | 0.114 | 0.109 | 0.100 | 0.095 | 0.078 | 0.073 | 0.109 | 0.135 |
| gold M2f concept_logreg | 0.154 | 0.134 | 0.127 | 0.094 | 0.105 | 0.098 | 0.092 | 0.094 | 0.070 | 0.069 | 0.084 | 0.122 |
| gold B4s clip_logreg | 0.163 | 0.134 | 0.122 | 0.079 | 0.101 | 0.083 | 0.098 | 0.094 | 0.066 | 0.075 | 0.089 | 0.119 |
| B3 clip_img | 0.144 | 0.107 | 0.059 | 0.067 | 0.090 | 0.084 | 0.081 | 0.069 | 0.086 | 0.097 | 0.090 | 0.102 |
| gold rules clip | 0.154 | 0.137 | 0.136 | 0.088 | 0.084 | 0.111 | 0.114 | 0.084 | 0.086 | 0.081 | 0.083 | 0.116 |
| B3 clip_sum | 0.133 | 0.060 | 0.032 | 0.054 | 0.075 | 0.073 | 0.062 | 0.061 | 0.062 | 0.073 | 0.069 | 0.080 |
| B2 dense_text+cap | 0.154 | 0.069 | 0.032 | 0.058 | 0.081 | 0.081 | 0.092 | 0.058 | 0.081 | 0.083 | 0.086 | 0.090 |
| B7 category | 0.140 | 0.141 | 0.141 | 0.107 | 0.078 | 0.084 | 0.084 | 0.078 | 0.084 | 0.084 | 0.084 | 0.117 |
| B1 bm25_text+cap | 0.135 | 0.034 | 0.027 | 0.069 | 0.076 | 0.055 | 0.066 | 0.055 | 0.062 | 0.064 | 0.056 | 0.078 |
| B1 bm25_text | 0.131 | 0.039 | 0.030 | 0.049 | 0.080 | 0.057 | 0.066 | 0.056 | 0.065 | 0.064 | 0.058 | 0.075 |
| B3 clip_txt | 0.122 | 0.047 | 0.028 | 0.039 | 0.066 | 0.059 | 0.059 | 0.058 | 0.055 | 0.072 | 0.061 | 0.068 |

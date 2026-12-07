# Gold-trained systems (induction-half human judgments)

Generated 2026-09-14 10:34. Stable tie-break (evaluate); E1 reports tie-averaged numbers.

| System | ndcg@10 | ndcg@20 | ap | r@50 | implicit_r@20 |
|---|---|---|---|---|---|
| B4s clip_logreg | 0.563 | 0.517 | 0.390 | 0.295 | 0.050 |
| M2f concept_logreg | 0.522 | 0.485 | 0.373 | 0.303 | 0.045 |
| attr head | 0.766 | 0.708 | 0.537 | 0.414 | 0.126 |
| rules clip | 0.450 | 0.446 | 0.347 | 0.292 | 0.037 |
| rules clip greedy | 0.489 | 0.453 | 0.348 | 0.297 | 0.060 |
| rules clip hard | 0.190 | 0.180 | 0.174 | 0.160 | 0.020 |
| rules both | 0.799 | 0.726 | 0.548 | 0.433 | 0.155 |
| rules both greedy | 0.790 | 0.720 | 0.530 | 0.426 | 0.157 |
| rules both hard | 0.403 | 0.423 | 0.335 | 0.303 | 0.103 |
| rules both unbounded | 0.822 | 0.729 | 0.555 | 0.453 | 0.173 |
| rules both 3x3 | 0.778 | 0.711 | 0.529 | 0.424 | 0.168 |
| rules both 8x4 | 0.807 | 0.739 | 0.550 | 0.433 | 0.142 |
| rules both bank_only | 0.756 | 0.703 | 0.532 | 0.427 | 0.165 |
| rules both prompts_only | 0.756 | 0.704 | 0.531 | 0.438 | 0.120 |
| rules both random | 0.711 | 0.677 | 0.524 | 0.436 | 0.096 |
| rules both max_modality | 0.775 | 0.723 | 0.549 | 0.435 | 0.145 |
| rules both prompts_A | 0.745 | 0.699 | 0.533 | 0.435 | 0.137 |
| rules both prompts_B | 0.758 | 0.699 | 0.536 | 0.430 | 0.137 |
| rules both prompts_author | 0.736 | 0.686 | 0.537 | 0.447 | 0.143 |
| fusion a=0.8 | 0.672 | 0.606 | 0.450 | 0.345 | 0.048 |

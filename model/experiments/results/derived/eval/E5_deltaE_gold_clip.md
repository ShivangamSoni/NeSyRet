# E5 explanation faithfulness, computed half (features\rules\gold_rules_clip\rules_tuned.json/goldtrain, features clip; this rule set alone scores nDCG@10 0.452 on qrels v1, stable ties)

Generated 2026-09-14 10:43. 12 queries x top-10 of `ours soft` = 120 pairs; 118 carry a fired clause. Delta-E = score minus the score with the cited predicates zeroed; control = the same number of uncited predicates zeroed at random (5 draws).

Overall: Delta-E mean 0.381, median 0.363, share > 0.1: 0.97; random control mean 0.001; documents leaving the top-10 after the counterfactual: 1.00; top-10 documents without any fired clause: 2/120.

| Query | with explanation | cited predicates (mean) | Delta-E mean | median | random control | leave top-10 |
|---|---|---|---|---|---|---|
| Q1 | 10/10 | 5.8 | 0.188 | 0.224 | 0.002 | 1.00 |
| Q2 | 10/10 | 5.5 | 0.605 | 0.652 | 0.002 | 1.00 |
| Q3 | 10/10 | 6.2 | 0.465 | 0.490 | 0.000 | 1.00 |
| Q4 | 10/10 | 11.1 | 0.328 | 0.323 | 0.000 | 1.00 |
| Q5 | 10/10 | 5.4 | 0.353 | 0.350 | 0.000 | 1.00 |
| Q6 | 8/10 | 4.8 | 0.212 | 0.212 | 0.000 | 1.00 |
| Q7 | 10/10 | 6.5 | 0.355 | 0.347 | 0.001 | 1.00 |
| Q8 | 10/10 | 10.5 | 0.559 | 0.561 | 0.001 | 1.00 |
| Q9 | 10/10 | 7.5 | 0.305 | 0.296 | 0.001 | 1.00 |
| Q10 | 10/10 | 9.1 | 0.482 | 0.493 | 0.000 | 1.00 |
| Q11 | 10/10 | 6.4 | 0.260 | 0.251 | 0.000 | 1.00 |
| Q12 | 10/10 | 7.7 | 0.429 | 0.430 | 0.000 | 1.00 |

Pairs with text, caption and rendered explanation: `results/derived/eval/E5_pairs_gold_clip.jsonl` (pool for the 60-pair human study).

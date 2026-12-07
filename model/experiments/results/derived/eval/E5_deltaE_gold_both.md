# E5 explanation faithfulness, computed half (features\rules\gold_rules_both\rules_tuned.json/goldtrain, features both; this rule set alone scores nDCG@10 0.811 on qrels v1, stable ties)

Generated 2026-09-14 10:43. 12 queries x top-10 of `ours soft` = 120 pairs; 120 carry a fired clause. Delta-E = score minus the score with the cited predicates zeroed; control = the same number of uncited predicates zeroed at random (5 draws).

Overall: Delta-E mean 0.504, median 0.472, share > 0.1: 1.00; random control mean 0.000; documents leaving the top-10 after the counterfactual: 1.00; top-10 documents without any fired clause: 0/120.

| Query | with explanation | cited predicates (mean) | Delta-E mean | median | random control | leave top-10 |
|---|---|---|---|---|---|---|
| Q1 | 10/10 | 4.2 | 0.396 | 0.401 | 0.000 | 1.00 |
| Q2 | 10/10 | 6.9 | 0.657 | 0.724 | 0.000 | 1.00 |
| Q3 | 10/10 | 8.9 | 0.686 | 0.686 | 0.000 | 1.00 |
| Q4 | 10/10 | 9.1 | 0.499 | 0.521 | 0.001 | 1.00 |
| Q5 | 10/10 | 6.4 | 0.492 | 0.475 | 0.000 | 1.00 |
| Q6 | 10/10 | 4.7 | 0.322 | 0.315 | 0.000 | 1.00 |
| Q7 | 10/10 | 4.4 | 0.369 | 0.402 | 0.000 | 1.00 |
| Q8 | 10/10 | 7.6 | 0.661 | 0.663 | 0.000 | 1.00 |
| Q9 | 10/10 | 4.9 | 0.575 | 0.577 | 0.001 | 1.00 |
| Q10 | 10/10 | 6.8 | 0.542 | 0.561 | 0.002 | 1.00 |
| Q11 | 10/10 | 2.9 | 0.395 | 0.364 | 0.000 | 1.00 |
| Q12 | 10/10 | 8.7 | 0.455 | 0.455 | 0.000 | 1.00 |

Pairs with text, caption and rendered explanation: `results/derived/eval/E5_pairs_gold_both.jsonl` (pool for the 60-pair human study).

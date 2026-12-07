# Cross-validation on the judged test memes: rules and heads trained on human labels of the test collection

Generated 2026-09-14 10:41. 5 folds stratified on the MAMI label; each fold trains on the other 800 human-judged memes and evaluates on its own 200; numbers are fold means. Vocabulary of the reported model, DNF width 5x4, bounded tuning; minimum clause support 5. Diagnostic only; the reported model is trained on the training judgments.

| System | ndcg@10 | ndcg@20 | ap | r@50 | implicit_r@20 |
|---|---|---|---|---|---|
| rules, human-induced greedy | 0.561 | 0.576 | 0.496 | 0.748 | 0.319 |
| rules, human-induced tuned (3-seed mean) | 0.595 | 0.617 | 0.533 | 0.760 | 0.365 |
| B4s raw CLIP, human-trained | 0.479 | 0.505 | 0.429 | 0.714 | 0.383 |
| M2f concept head, human-trained | 0.638 | 0.640 | 0.563 | 0.799 | 0.403 |

## Whole-collection evaluation of the out-of-fold scores (comparable with E1)

| System | ndcg@10 | ndcg@20 | ap | r@50 | implicit_r@20 |
|---|---|---|---|---|---|
| rules, human-induced greedy | 0.630 | 0.606 | 0.435 | 0.343 | 0.065 |
| rules, human-induced tuned (3-seed mean) | 0.718 | 0.650 | 0.493 | 0.370 | 0.096 |
| B4s raw CLIP, human-trained | 0.534 | 0.508 | 0.392 | 0.314 | 0.115 |
| M2f concept head, human-trained | 0.744 | 0.678 | 0.528 | 0.417 | 0.129 |

Per-query nDCG@10 (fold mean):

| System | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Q11 | Q12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rules, human-induced greedy | 0.32 | 0.69 | 0.89 | 0.47 | 0.74 | 0.06 | 0.52 | 0.77 | 0.35 | 0.90 | 0.38 | 0.63 |
| rules, human-induced tuned (3-seed mean) | 0.34 | 0.69 | 0.89 | 0.53 | 0.78 | 0.09 | 0.63 | 0.84 | 0.40 | 0.90 | 0.41 | 0.65 |
| B4s raw CLIP, human-trained | 0.17 | 0.61 | 0.86 | 0.42 | 0.68 | 0.15 | 0.34 | 0.62 | 0.41 | 0.71 | 0.16 | 0.61 |
| M2f concept head, human-trained | 0.56 | 0.85 | 0.89 | 0.48 | 0.80 | 0.19 | 0.61 | 0.73 | 0.41 | 0.91 | 0.49 | 0.71 |

Human-induced rule sets per fold: `results/derived/eval/E7_human_rules_fold<k>.json`.

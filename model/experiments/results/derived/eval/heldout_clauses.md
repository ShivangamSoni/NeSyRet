# Unseen clauses: Q4, Q7, Q9, Q11 held out of the vocabulary

Generated 2026-09-15 11:19. Bank `mami_l14h_k200` mined with the other eight queries; the four queries' prompt predicates dropped; 17 attributes dropped (A04, A14, A18, A26, A27, A28, A29, A30, A31, A35, A36, A37, A38, A42, A44, A45, A46) by the conservative rule over attribute_cards_KK.json, attribute_cards_SS.json. Reduced vocabulary 515 predicates. Formulas induced from the human training judgments of the held-out clauses on that vocabulary, no perception retraining; nDCG@10 on the human qrels, stable tie-break.

| Clause | rules, full vocabulary (reported) | rules, held-out vocabulary | linear head, full | linear head, held-out |
|---|---|---|---|---|
| Q4 | 0.778 | 0.699 | 0.662 | 0.532 |
| Q7 | 0.834 | 0.078 | 0.845 | 0.507 |
| Q9 | 0.826 | 0.547 | 0.821 | 0.357 |
| Q11 | 0.849 | 0.298 | 0.801 | 0.293 |
| Q1 (seen) | 0.520 | 0.558 | 0.687 | 0.653 |
| Q2 (seen) | 1.000 | 0.752 | 0.664 | 0.667 |
| Q3 (seen) | 0.860 | 0.812 | 1.000 | 1.000 |
| Q5 (seen) | 0.922 | 1.000 | 0.927 | 0.922 |
| Q6 (seen) | 0.385 | 0.365 | 0.127 | 0.183 |
| Q8 (seen) | 1.000 | 0.863 | 1.000 | 1.000 |
| Q10 (seen) | 1.000 | 1.000 | 0.922 | 0.931 |
| Q12 (seen) | 0.610 | 0.671 | 0.741 | 0.814 |
| held-out mean | 0.822 | 0.406 | 0.782 | 0.422 |

## Labelled-example curve on the held-out vocabulary (nDCG@10, mean of 3 subsamples of the induction half)

| training memes | Q4 | Q7 | Q9 | Q11 | mean |
|---|---|---|---|---|---|
| 50 | 0.000 | 0.000 | 0.425 | 0.101 | 0.131 |
| 100 | 0.152 | 0.024 | 0.420 | 0.077 | 0.168 |
| 250 | 0.471 | 0.095 | 0.372 | 0.109 | 0.262 |
| 500 | 0.629 | 0.055 | 0.519 | 0.102 | 0.326 |
| 1000 (all) | 0.699 | 0.078 | 0.547 | 0.298 | 0.406 |

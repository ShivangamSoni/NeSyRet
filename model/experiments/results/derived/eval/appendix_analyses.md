# Analyses of the online appendix

## 1. Paired comparisons over the twelve queries

Macro averages recomputed here (20 tie-breaking orders, each system on its own):

| System | nDCG@10 | MAP | implicit-only nDCG@10 | explicit-only nDCG@10 | implicit R@20 |
|---|---|---|---|---|---|
| NeSyRet | 0.799 | 0.548 | 0.292 | 0.791 | 0.155 |
| Gemma API | 0.716 | 0.555 | 0.334 | 0.700 | 0.144 |
| Gemma local | 0.735 | 0.493 | 0.296 | 0.720 | 0.117 |
| predicate head | 0.766 | 0.537 | 0.257 | 0.749 | 0.126 |
| cascade K=20 | 0.850 | 0.565 | 0.357 | 0.835 | 0.155 |
| cascade K=50 | 0.850 | 0.574 | 0.373 | 0.832 | 0.161 |

Per-query nDCG@10:

| System | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Q11 | Q12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NeSyRet | 0.52 | 1.00 | 0.86 | 0.78 | 0.92 | 0.39 | 0.83 | 1.00 | 0.83 | 1.00 | 0.85 | 0.61 |
| Gemma API | 0.77 | 0.89 | 0.78 | 0.24 | 0.83 | 0.17 | 0.84 | 0.73 | 0.94 | 0.82 | 0.69 | 0.89 |
| Gemma local | 0.85 | 0.87 | 0.79 | 0.28 | 0.78 | 0.41 | 0.82 | 0.63 | 0.96 | 0.84 | 0.75 | 0.82 |
| predicate head | 0.69 | 0.66 | 1.00 | 0.66 | 0.93 | 0.13 | 0.85 | 1.00 | 0.82 | 0.92 | 0.80 | 0.74 |
| cascade K=20 | 0.83 | 1.00 | 0.86 | 0.93 | 0.92 | 0.53 | 0.86 | 0.86 | 0.89 | 1.00 | 0.86 | 0.65 |
| cascade K=50 | 0.77 | 1.00 | 0.86 | 0.92 | 0.92 | 0.53 | 0.84 | 0.86 | 0.89 | 1.00 | 0.74 | 0.87 |

Per-query implicit-only nDCG@10 (number of implicit relevant memes in brackets):

| System | Q1 (3) | Q2 (7) | Q3 (107) | Q4 (15) | Q5 (29) | Q6 (6) | Q7 (9) | Q8 (3) | Q9 (6) | Q10 (27) | Q11 (15) | Q12 (76) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NeSyRet | 0.26 | 0.00 | 0.79 | 0.07 | 0.64 | 0.09 | 0.22 | 0.00 | 0.00 | 0.84 | 0.33 | 0.27 |
| Gemma API | 0.60 | 0.12 | 0.65 | 0.03 | 0.61 | 0.15 | 0.15 | 0.00 | 0.41 | 0.49 | 0.23 | 0.57 |
| Gemma local | 0.53 | 0.03 | 0.67 | 0.06 | 0.52 | 0.18 | 0.16 | 0.00 | 0.30 | 0.58 | 0.07 | 0.44 |

Paired differences (A minus B), exact sign-flip test, bootstrap 95% interval over queries:

| A | B | metric | A | B | difference | 95% interval | p | A higher / B higher |
|---|---|---|---|---|---|---|---|---|
| NeSyRet | Gemma API | nDCG@10 | 0.799 | 0.716 | +0.083 | -0.039 to +0.205 | 0.234 | 8 / 4 |
| NeSyRet | Gemma API | MAP | 0.548 | 0.555 | -0.007 | -0.070 to +0.051 | 0.867 | 7 / 5 |
| NeSyRet | Gemma API | implicit-only nDCG@10 | 0.292 | 0.334 | -0.042 | -0.162 to +0.075 | 0.529 | 6 / 5 |
| NeSyRet | Gemma API | explicit-only nDCG@10 | 0.791 | 0.700 | +0.091 | -0.039 to +0.219 | 0.215 | 8 / 4 |
| NeSyRet | Gemma API | implicit R@20 | 0.155 | 0.144 | +0.011 | -0.035 to +0.057 | 0.660 | 5 / 4 |
| NeSyRet | Gemma local | nDCG@10 | 0.799 | 0.735 | +0.064 | -0.060 to +0.188 | 0.358 | 8 / 4 |
| NeSyRet | Gemma local | MAP | 0.548 | 0.493 | +0.055 | +0.002 to +0.105 | 0.072 | 10 / 2 |
| NeSyRet | Gemma local | implicit-only nDCG@10 | 0.292 | 0.296 | -0.004 | -0.104 to +0.092 | 0.924 | 6 / 5 |
| NeSyRet | Gemma local | explicit-only nDCG@10 | 0.791 | 0.720 | +0.071 | -0.058 to +0.200 | 0.327 | 8 / 4 |
| NeSyRet | Gemma local | implicit R@20 | 0.155 | 0.117 | +0.038 | -0.028 to +0.112 | 0.355 | 6 / 3 |
| cascade K=20 | Gemma API | nDCG@10 | 0.850 | 0.716 | +0.134 | +0.021 to +0.263 | 0.048 | 10 / 2 |
| cascade K=20 | Gemma API | MAP | 0.565 | 0.555 | +0.010 | -0.045 to +0.066 | 0.736 | 7 / 5 |
| cascade K=20 | NeSyRet | nDCG@10 | 0.850 | 0.799 | +0.051 | -0.005 to +0.116 | 0.125 | 7 / 1 |
| cascade K=20 | NeSyRet | MAP | 0.565 | 0.548 | +0.017 | +0.001 to +0.038 | 0.102 | 8 / 2 |
| cascade K=50 | Gemma API | nDCG@10 | 0.850 | 0.716 | +0.134 | +0.040 to +0.256 | 0.012 | 9 / 3 |
| cascade K=50 | Gemma API | MAP | 0.574 | 0.555 | +0.018 | -0.044 to +0.082 | 0.597 | 8 / 4 |
| NeSyRet | predicate head | nDCG@10 | 0.799 | 0.766 | +0.032 | -0.046 to +0.118 | 0.484 | 6 / 5 |
| NeSyRet | predicate head | MAP | 0.548 | 0.537 | +0.011 | -0.029 to +0.051 | 0.605 | 6 / 6 |

Tie-breaking spread of Gemma API: macro nDCG@10 over ten other sets of 20 orders ranges 0.720 to 0.735 (10 distinct score values per query on average).

Tie-breaking spread of Gemma local: macro nDCG@10 over ten other sets of 20 orders ranges 0.730 to 0.751 (10 distinct score values per query on average).

Tie-breaking spread of NeSyRet: macro nDCG@10 over ten other sets of 20 orders ranges 0.799 to 0.799 (1000 distinct score values per query on average).

With 500 tie-breaking orders per system (stable to the third decimal):

| A | B | metric | A | B | difference | 95% interval | p | A higher / B higher |
|---|---|---|---|---|---|---|---|---|
| NeSyRet | Gemma API | nDCG@10 | 0.799 | 0.728 | +0.070 | -0.049 to +0.185 | 0.289 | 8 / 4 |
| NeSyRet | Gemma API | MAP | 0.548 | 0.558 | -0.009 | -0.071 to +0.048 | 0.789 | 6 / 6 |
| NeSyRet | Gemma API | implicit-only nDCG@10 | 0.292 | 0.340 | -0.048 | -0.166 to +0.065 | 0.466 | 5 / 6 |
| NeSyRet | Gemma API | explicit-only nDCG@10 | 0.791 | 0.712 | +0.078 | -0.048 to +0.199 | 0.257 | 8 / 4 |
| NeSyRet | Gemma API | implicit R@20 | 0.155 | 0.144 | +0.011 | -0.035 to +0.055 | 0.676 | 5 / 4 |
| NeSyRet | Gemma local | nDCG@10 | 0.799 | 0.743 | +0.056 | -0.063 to +0.174 | 0.390 | 8 / 4 |
| NeSyRet | Gemma local | MAP | 0.548 | 0.495 | +0.054 | +0.000 to +0.104 | 0.076 | 10 / 2 |
| NeSyRet | Gemma local | implicit-only nDCG@10 | 0.292 | 0.299 | -0.007 | -0.103 to +0.085 | 0.886 | 6 / 5 |
| NeSyRet | Gemma local | explicit-only nDCG@10 | 0.791 | 0.730 | +0.061 | -0.062 to +0.184 | 0.371 | 8 / 4 |
| NeSyRet | Gemma local | implicit R@20 | 0.155 | 0.116 | +0.039 | -0.025 to +0.112 | 0.330 | 6 / 4 |
| cascade K=20 | Gemma API | nDCG@10 | 0.850 | 0.728 | +0.121 | +0.011 to +0.242 | 0.067 | 10 / 2 |
| cascade K=20 | NeSyRet | nDCG@10 | 0.850 | 0.799 | +0.051 | -0.005 to +0.116 | 0.125 | 7 / 1 |
| cascade K=50 | Gemma API | nDCG@10 | 0.850 | 0.728 | +0.122 | +0.033 to +0.234 | 0.019 | 8 / 4 |

## 2. How much of the ranking score the displayed explanation carries

The three seeds hold 468 literals in total; 0 of them are negated. All seeds have the same clauses (same predicates): True.
Clauses per formula: Q1 5, Q2 5, Q3 5, Q4 5, Q5 5, Q6 5, Q7 5, Q8 5, Q9 5, Q10 5, Q11 5, Q12 5.

The 120 memes in the twelve top tens (ranked by the averaged score):

- mean averaged score 0.863; mean score from the displayed clauses alone 0.781; mean score from the single heaviest displayed clause 0.496
- share of the score carried by the displayed clauses: mean 89.9%, median 94.3%, minimum 56.7%; at least 90% for 75 memes, at least 95% for 57, below 50% for 0
- share carried by the single clause that the qualitative table shows: mean 57.7%, median 60.4%
- memes with no strictly satisfied clause (empty explanation): 0; displayed clauses per meme: mean 2.90, range 1 to 5
- part of the score that comes from clauses that do not strictly fire: mean 0.082, median 0.050, maximum 0.345
- memes for which the three seeds fire exactly the same clauses: 62 of 120

Per query (means over its top ten):

| Query | score | from displayed clauses | share | from heaviest clause | clauses displayed | empty |
|---|---|---|---|---|---|---|
| Q1 | 0.930 | 0.866 | 93.0% | 0.808 | 2.2 | 0 |
| Q2 | 0.868 | 0.830 | 95.6% | 0.563 | 3.1 | 0 |
| Q3 | 0.953 | 0.951 | 99.8% | 0.562 | 4.9 | 0 |
| Q4 | 0.912 | 0.893 | 97.9% | 0.514 | 3.7 | 0 |
| Q5 | 0.908 | 0.835 | 91.8% | 0.292 | 2.9 | 0 |
| Q6 | 0.817 | 0.576 | 70.5% | 0.382 | 1.6 | 0 |
| Q7 | 0.793 | 0.697 | 88.0% | 0.599 | 1.8 | 0 |
| Q8 | 0.891 | 0.843 | 94.7% | 0.414 | 3.8 | 0 |
| Q9 | 0.805 | 0.644 | 80.0% | 0.462 | 2.3 | 0 |
| Q10 | 0.869 | 0.788 | 90.6% | 0.586 | 2.2 | 0 |
| Q11 | 0.689 | 0.535 | 77.1% | 0.441 | 1.5 | 0 |
| Q12 | 0.919 | 0.915 | 99.6% | 0.328 | 4.8 | 0 |

By the judges' grade of the retrieved meme:

| Grade | memes | share from displayed clauses |
|---|---|---|
| relevant (1 or 2) | 97 | 91.1% |
| non-relevant | 23 | 84.6% |

Ranking the whole collection in four ways (macro nDCG@10 / MAP):

| Score used to rank | nDCG@10 | MAP |
|---|---|---|
| full averaged soft score (the model) | 0.799 | 0.548 |
| soft score of the strictly satisfied clauses only (what the explanation lists) | 0.789 | 0.505 |
| soft score of the single heaviest satisfied clause | 0.596 | 0.417 |
| strict reading: weight of the heaviest satisfied clause (first seed) | 0.465 | 0.341 |

Top-ten overlap between the full score and the displayed-clauses score: 75.0%.
Under the strict reading a query has on average 5.2 distinct score values, and 190 of the 1,000 memes satisfy at least one clause, so its top ten is decided mostly by tie-breaking.
Relevant test memes that strictly satisfy at least one clause of their query: 645 of 925 (69.7%).

## 3. Editing a formula: removing one clause of Q6

The Q6 formula (first seed):

1. Q6:women portrayed as incapable of doing technical jobs@img AND kitchen-woman-women@img AND attr:A13 a workplace, office, job, boss or profes  [weight 0.61; satisfied by 48 test memes, 5 of them relevant]
2. attr:A15 a woman is said to be hired, promoted or  [weight 0.39; satisfied by 1 test memes, 1 of them relevant]
3. Q1:a female driver completely botching a simple parking job@img AND Q6:a male boss winking while handing a promotion letter to a secretary in a short skirt@txt AND man-woman-suit@txt  [weight 0.87; satisfied by 52 test memes, 5 of them relevant]
4. woman-standing-barbell@txt AND attr:A13 a workplace, office, job, boss or profes AND bikini-purple-woman@img  [weight 0.93; satisfied by 6 test memes, 0 of them relevant]
5. attr:A16 the meme claims women are unfit for a jo AND Q6:women portrayed as incapable of doing technical jobs@img AND Q6:women portrayed as incapable of doing technical jobs@txt  [weight 0.75; satisfied by 0 test memes, 0 of them relevant]

Its top ten: 16054.jpg grade 2 clauses [1, 3]; 17051.jpg grade 0 clauses [1, 3]; 15566.jpg grade 0 clauses [1]; 15838.jpg grade 0 clauses [1]; 15300.jpg grade 0 clauses [1]; 15442.jpg grade 1 clauses [1, 3]; 15755.jpg grade 2 clauses [1]; 15158.jpg grade 0 clauses [1, 3, 4]; 15648.jpg grade 0 clauses [1]; 15081.jpg grade 0 clauses [1, 3]

| Formula | Q6 nDCG@10 | Q6 MAP | non-relevant in the Q6 top ten | macro nDCG@10 |
|---|---|---|---|---|
| as trained | 0.385 | 0.211 | 7 | 0.799 |
| without clause 1 | 0.336 | 0.208 | 7 | 0.794 |
| without clause 2 | 0.385 | 0.201 | 7 | 0.799 |
| without clause 3 | 0.388 | 0.201 | 7 | 0.799 |
| without clause 4 | 0.431 | 0.209 | 7 | 0.802 |
| without clause 5 | 0.386 | 0.204 | 7 | 0.799 |

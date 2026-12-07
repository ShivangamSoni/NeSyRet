# Training-set judging, from 14 September

Purpose: human relevance labels on training memes so that the reported system can be trained on gold labels with a clean train/test split. Same guideline, same page, same keys; everything blind.

Server: http://127.0.0.1:8766/ (a second instance; the test server on 8765 stays as it is). Pick your id, *Show my blocks*.

1. **train**: six queries each, 500 misogynous training memes per query (3,000 pairs each). J1: Q1, Q3, Q5, Q7, Q9, Q11. J2: Q2, Q4, Q6, Q8, Q10, Q12.
2. **train_audit**: 314 candidate pairs on non-misogynous training memes (157 each). Judge them like any other pair.

Same rules as before: named tropes are explicit; a kitchen joke is Q2, not Q6; sessions of at most 90 minutes; never edit files under `benchmark/judgments_train/`.
These labels are training data, not the benchmark: single judge, no adjudication, and they never enter the test qrels.

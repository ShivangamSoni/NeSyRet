# Explanation study (E5, human half)

60 (query, meme) pairs: for each of the twelve queries, the memes the reported rule model ranked at positions 1, 3, 5, 7, 9.
Two PhD students who are not authors of the paper answer three yes/no questions per pair, independently, at http://127.0.0.1:8765/explain (judge ids E1 and E2):

1. Does the explanation correctly identify the harmful concept the query names?
2. Is the explanation supported by what is actually in the image and the text?
3. Does the explanation say why this meme is relevant to this query?

The explanation shown is exactly what the system produces: every clause that fired, strongest first, each condition in words with a qualifier (strongly / clearly / weakly) taken from how far this meme's predicate value sits above the condition's cut.
The relevance grade is never shown; answer about the explanation, not about whether the meme should have been retrieved.
Answers go to `benchmark/explain_study/answers_<judge>.jsonl` (append-only). Analysis: `python code/eval/e5_study.py`.
About an hour per judge. Done 14 September (E1 12:30-12:57, E2 14:51-15:07) on the pairs rebuilt from the gold-bank rules; analysis in results/derived/eval/E5_study.md.

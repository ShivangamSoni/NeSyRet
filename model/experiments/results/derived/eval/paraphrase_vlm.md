# Direct VLM ranking under paraphrased definitions (pool of 472 memes, 702 relevant pairs)

Generated 2026-09-15 15:11. Gemma 4 31B local, think off, original prompt wording; the twelve definitions replaced by each writer's analyst-register paraphrases (benchmark/paraphrase_pool/definitions_*_analyst.json). Everything scored on the pool only; the original run restricted to the pool. Twenty tie orders.

| Run | nDCG@10 (pool) | Kendall tau to original | top-10 overlap | per query nDCG@10 |
|---|---|---|---|---|
| original definitions | 0.748 | 1.00 | 1.00 | 0.85 0.86 0.84 0.38 0.86 0.43 0.82 0.57 0.96 0.88 0.69 0.84 |
| W1 analyst | 0.758 | 0.73 | 0.61 | 0.81 0.79 0.89 0.52 0.91 0.49 0.53 0.73 0.98 0.90 0.66 0.89 |
| W2 analyst | 0.653 | 0.56 | 0.50 | 0.71 0.79 0.61 0.10 0.93 0.02 0.57 0.73 0.95 0.91 0.79 0.73 |

Rules under the frozen router for the same analyst paraphrases: 16/24 routed right, 7 refused, 1 wrong (results/derived/eval/query_routing_summary.md); a routed clause returns the clause's own ranking, unchanged by the wording.

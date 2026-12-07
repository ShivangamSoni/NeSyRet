# Request: rewrite the prompt predicates blind (sensitivity check)

For one PhD student who has **not** seen `features/prompts/predicates.json`. About 20 minutes.

Why: our best model uses 48 short CLIP prompts, four per query, written from the query cards. We need to know how much the result depends on the exact wording. Your rewrite is scored with the same pipeline; if the two prompt sets land within a couple of points of each other, the method is robust to wording and we say so in the paper; if not, we report that too.

## What to do

1. Open `benchmark/guideline.md`, section 7 (the twelve query cards). Read only the "2:" line of each card.
2. For each query, write **four** short phrases, each describing one concrete thing a meme might show or say that would make it clearly relevant (grade 2). Style: plain noun phrases or short sentences a search engine would understand, for example "a woman with a black eye as a joke" or "make me a sandwich". Mix picture-like phrases and text-like phrases. Do not reuse the card wording verbatim; describe the thing in your own words.
3. Do not look at any labels, the pilot report, the rules, or any meme.
4. Save as `benchmark/review/prompts_rewrite_<yourid>.json` in this shape:

```json
{"Q1": ["...", "...", "...", "..."], "Q2": ["...", "...", "...", "..."], "...": []}
```

Tell me when it is there. Nothing else is needed.

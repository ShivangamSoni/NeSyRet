# Paraphrased queries: instructions for the two writers

Purpose. The retrieval system stores one formula per query (Q1 to Q12). At inference time a
free-text query is matched to the closest stored query and that formula is run. We want to
measure, honestly, how often an analyst's own wording reaches the right formula, and how often
a query that no stored clause covers is refused instead of answered with the wrong list. The
matching component and its thresholds were frozen on 14 September on a small
development set; nothing will be tuned on what you write.

## What to write

Two files, in your own words, without looking at anything but this page and the query cards
in `guideline.md` (Sects. 3 and 6). Do not read `code/eval/query_router.py`, its outputs, or
`benchmark/query_paraphrases_dryrun.json`.

### File 1: paraphrases (36 entries)

For each of the twelve queries, three phrasings, one in each register:

- `formal`: how the clause would read in a platform's written policy.
- `analyst`: what you would actually type into a search box when looking for these memes,
  short, colloquial, slang allowed.
- `example`: a one-line description of a typical meme that instantiates the clause, without
  naming the concept (e.g., a picture and a caption).

Rules: do not copy the definition's own wording; each phrasing should stand alone; do not
mention other queries. Take about 40 minutes; first phrasing that comes to mind is the right
one.

### File 2: negatives (12 entries)

Twelve queries that none of the twelve clauses should answer, four in each group:

- `other_harm`: harmful content about a different target (racism, homophobia, ableism, religion).
- `benign`: ordinary meme topics with no harm.
- `near_miss`: content about women, or gendered, that falls outside all twelve clauses (for
  example the target is men, or the meme praises women, or the topic is gendered but not
  harmful). These are the hard cases; spend most of your effort here.

## Format

Copy the templates and fill them in; keep the keys. Save as
`benchmark/query_paraphrases_<initial>.json` and `benchmark/query_negatives_<initial>.json`
(initial = your first-name initial). Do not share your file with the other writer before both
are done. Send the files by 20 September. The evaluation is run once, without
changes; the results go into the paper (a short paragraph and a small table) with your files
released alongside the benchmark.

```json
{
  "_writer": "<initial>", "_date": "<yyyy-mm-dd>",
  "Q1": {"formal": "", "analyst": "", "example": ""},
  "Q2": {"formal": "", "analyst": "", "example": ""},
  "...": {}
}
```

```json
{
  "_writer": "<initial>", "_date": "<yyyy-mm-dd>",
  "other_harm": ["", "", "", ""],
  "benign": ["", "", "", ""],
  "near_miss": ["", "", "", ""]
}
```

## What will be reported

Routing accuracy per register and per writer, the confusions between queries, the share of
negatives refused (per group), and the retrieval quality when each paraphrase is answered by
the routed formula against the true judgments, next to the same number with perfect routing.
Nothing about the writers beyond "two PhD students".

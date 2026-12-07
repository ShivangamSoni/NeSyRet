# Mapping the fifty attributes to the query cards: instructions for the two mappers

Purpose. The unseen-clause experiment (review response, P3) holds out four of the twelve queries and asks
whether a formula for a held-out clause can still be induced from a vocabulary that was never written for it.
The fifty VLM attributes were written from the query cards, so we need to know, for each attribute, which
card it was written to serve. Nobody recorded that at the time, so two PhD students reconstruct it now,
independently. The conservative rule afterwards: an attribute is removed from the held-out vocabulary if
either mapper links it to a held-out clause.

## Files

- The attributes: `code/vlm_predicates/attributes.json` (ids A01 to A50, one question each). The same list is
  Table "The attribute list" in `paper/supplement.pdf`.
- The query cards: `benchmark/guideline.md`, Sect. 3 (definitions) and Sect. 6 (one card per query, Q1 to Q12).
- Template to fill: `benchmark/attribute_cards_template.json`. Save your copy as
  `benchmark/attribute_cards_<initial>.json`.

## What to do (about 25 minutes)

For each attribute, read its question and decide which query card it most directly serves.

- `primary`: one of `Q1` to `Q12`, or `none` if the attribute is generic scene or target description that no
  single card motivates (for example, whether a man is depicted, whether the target of the joke is a man,
  whether a sexist stereotype is criticised).
- `secondary`: zero or more further queries the attribute plausibly serves; leave `[]` if none.
- `note`: optional, one line.

Rules:

1. Use only the attribute text and the query cards. Do not open the rules, the results, the paper's Results
   section or the other mapper's file, and do not discuss attributes with the other mapper until both files
   are saved. The mapping must reflect what the attribute is about, not which query's formula ended up using it.
2. Decide by the card's concept, not by wording overlap alone: "the text orders a woman to cook, clean or
   serve" serves Q2 even if it could also fire on Q6 memes; put Q6 in `secondary` if you think so.
3. When torn between two queries as primary, pick one and put the other in `secondary`.
4. Work in order A01 to A50; do not skip.

## After both files are in

We report agreement on `primary`, list the disagreements, and build the held-out vocabulary
with the conservative rule above. No mapping is changed after the experiment runs; the two files are released
with the benchmark.

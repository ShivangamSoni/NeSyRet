# The model

NeSyRet is a neuro-symbolic ranker that retrieves memes by harm concept. It describes each meme
once, at indexing time, with named predicates. Each of the twelve queries is one logical
formula over these predicates, learned from judged examples. The formula is evaluated softly to
rank, and the clauses that a meme strictly satisfies are shown as the explanation of its score.

A note on names: the twelve queries have the identifiers Q1 to Q12, and a *clause* is one
conjunction inside a formula. The command-line flag that selects a query is called `--clause`.

```
model/
  src/nesyret/     the package (train, test, inference, feature extraction)
  artifacts/       the trained model: concept bank, prompt predicates, attribute list, the twelve
                   formulas (one file per tuning seed), router thresholds, the test-set scores
  dataset/         the twelve queries, the judging guideline, the collections, the human
                   judgments, and the feature caches (see dataset/README.md)
  experiments/     every experiment, baseline and ablation of the paper (own README)
  requirements.txt
```

## How the model works

1. **Perception, once per meme.** A frozen CLIP ViT-L/14 embeds the image and the transcription.
   A BLIP captioner describes the picture. A vision-language model (Gemma 4 31B) answers fifty
   descriptive yes/no questions about the meme (`artifacts/attributes.json`) without seeing any
   query; it is told to describe, not to judge harm.
2. **Predicates.** A bank of 185 named concepts mined from the MAMI training split
   (`artifacts/bank.*`) and 96 prompt phrases written from the query definitions
   (`artifacts/prompts.json`) each give two continuous predicates per meme, the cosine of its
   text and of its image to the concept in a modality-centred CLIP space; the fifty attributes
   are binary predicates. The vocabulary is 612 predicates.
3. **Formulas.** For each query, a formula in disjunctive normal form (at most five clauses of
   at most three literals) is induced greedily from the human judgments of the training split
   (`dataset/qrels/qrels_train.jsonl`), then its cuts and clause weights are tuned by a pairwise
   ranking loss. Three tuning seeds are fitted and their soft scores averaged; no seed is
   selected on any label. The formulas are `artifacts/rules_seed{0,1,2}.json`;
   `artifacts/formulas.txt` prints the first.
4. **Scoring and explaining.** The score of a meme for a query is a weighted noisy-OR over the
   formula's clauses of the product of soft literals (temperature 0.1). The explanation is the
   set of clauses that fire under the hard reading, each literal in words with a qualifier taken
   from the meme's own predicate value.
5. **A query in the analyst's own words** is routed to the closest stored query by a sentence
   encoder over the definition and the guideline's grade-2 criteria, and refused when the
   similarity or the margin to the runner-up is below the frozen thresholds
   (`artifacts/router.json`).

## Setup

```
pip install -r requirements.txt
pip install -e src          # or: set PYTHONPATH=src
```

Testing and inference on the released collection run from the released caches and need no
images. Training also reads `dataset/cache/clip_mami_train.npz`, the CLIP embeddings of the
10,000 MAMI training memes (123 MB). This file is too large for git: download it from the
Releases page of the repository and put it in `dataset/cache/`, or rebuild it from the MAMI
images with the `features` command below.

The three pretrained encoders (CLIP ViT-L/14, BLIP-large, all-mpnet-base-v2) are downloaded
from the Hugging Face hub on first use; set `HF_HUB_OFFLINE=1` afterwards.

## Commands (run from `model/`)

Evaluate the trained model on the 1,000-meme test collection against the human judgments
(nDCG@10 and the paper's other columns, per query and macro, averaged over 20 tie-breaking
orders):

```
python -m nesyret test
```

Rank the collection for a query, with the explanation of each result:

```
python -m nesyret infer --clause Q2 --k 10 --explain
```

Ask in your own words; the router either answers with a stored query or refuses:

```
python -m nesyret infer --query "memes telling women to get back in the kitchen" --explain
python -m nesyret infer --query "cats being lazy"
```

Score one new meme for every query (needs the image, its transcription, the encoders and the
attribute model; `--attributes file.json` supplies the fifty answers instead of calling it):

```
python -m nesyret infer --image path/to/meme.jpg --text "the text on the meme" --backend ollama --explain
```

Retrain the twelve formulas from the training judgments on the frozen vocabulary (a few
minutes on a CPU; needs `dataset/cache/clip_mami_train.npz`; writes the artefacts and reports
the test nDCG@10):

```
python -m nesyret train --out artifacts_retrained
python -m nesyret test --artifacts artifacts_retrained
```

Re-mine the concept bank as well (`--rebuild-bank`) needs the MAMI training csv under
`dataset/MAMI/TRAINING/` for the category labels.

Build the caches for a collection from the images (captions, CLIP embeddings, attributes);
the attribute step needs a local Ollama serving `gemma4:31b`, or `--backend api` with
`GOOGLE_API_KEY` set:

```
python -m nesyret features --collection mami_test --steps captions,clip,attributes --backend ollama
```

Rebuild only the large training cache `dataset/cache/clip_mami_train.npz` from the MAMI images
(the captions it needs are released):

```
python -m nesyret features --collection mami_train --steps clip
```

Print the formulas:

```
python -m nesyret formula
```

## Numbers in the paper

`python -m nesyret test` on the released artefacts reproduces the NeSyRet row of the paper's
main table: macro nDCG@10 0.799, MAP 0.548, implicit-only nDCG@10 0.292, explicit-only 0.791,
implicit recall at 20 0.155. Retraining with `train` reproduces the same formulas and score,
because induction is deterministic and the tuning seeds are fixed.

The attributes of the released caches were produced through the model provider's API
(`gemma-4-31b-it`, temperature 0, minimal thinking). The Ollama backend runs the same open
weights locally; answers can differ slightly between the two.

## Environment variables

`NESYRET_DATASET`, `NESYRET_CACHE`, `NESYRET_ARTIFACTS`, `NESYRET_MAMI` relocate the dataset,
the caches, the artefacts and the MAMI distribution; `OLLAMA_URL` points to the Ollama server
(default `http://localhost:11434`).

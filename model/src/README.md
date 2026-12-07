# `src/`: the NeSyRet package

`src/` holds the model as an installable Python package, `nesyret`. It contains everything
needed to train the twelve formulas, evaluate them on the test collection, and rank memes for a
stored query, a free-text query or a new image. Baselines and ablations live in
`../experiments/`, not here.

```
src/
  pyproject.toml          package metadata and dependencies (pip install -e src)
  nesyret/
    __main__.py           the command line: features, train, test, infer, formula
    config.py             paths, constants and the twelve query identifiers
    data.py               reads the dataset: queries, guideline cards, collections, judgments, caches
    textnorm.py           removes meme-site watermarks from transcriptions before embedding or mining
    clip.py               frozen CLIP ViT-L/14 embeddings of images and texts, and the per-collection cache
    captions.py           BLIP-large captions of the images (resumable)
    attributes.py         the fifty yes/no attributes from the vision-language model (Ollama or API backend)
    bank.py               the concept bank, the prompt predicates and the CLIP-side predicate columns
    induction.py          greedy induction of one formula per query, then ranking tuning of its numbers
    scoring.py            soft scoring (ranking), hard evaluation (explanation), RuleModel loader
    metrics.py            nDCG@10, MAP, recall and the tie-averaged evaluation of a score matrix
    router.py             routes a query in the analyst's own words to a stored query, or refuses
```

## What each module does

**`config.py`** resolves every path relative to `model/` (the parent of `src/`) and holds the
constants of the method: the query identifiers Q1 to Q12, the formula width (five clauses;
the inducer enumerates conjunctions of up to three literals), the soft-evaluation temperature
(0.1), the induction floors, the tuning steps and seeds, and the number of tie-breaking draws
used in evaluation. Environment variables
`NESYRET_DATASET`, `NESYRET_CACHE`, `NESYRET_ARTIFACTS`, `NESYRET_MAMI` and `OLLAMA_URL`
override the default locations.

**`data.py`** is the only module that reads the dataset directory. It returns the twelve
queries and their guideline cards, the test collection and the training sample, the human
judgments (`qrels_test`, `qrels_train`), and the three feature caches (captions, CLIP
embeddings, attributes) of a collection. Meme identifiers have the form `test/15236.jpg`.

**`textnorm.py`** strips watermarks such as `imgflip.com` from a transcription. Every
predicate reads the normalised text.

**`clip.py`**, **`captions.py`** and **`attributes.py`** build the three caches from the images.
CLIP and BLIP are downloaded from the Hugging Face hub on first use. The attribute model is
Gemma 4 31B, served either by a local Ollama (`--backend ollama`, model `gemma4:31b`) or through
the provider's API (`--backend api`, needs `GOOGLE_API_KEY`). The released caches were built
with the API backend; the release runs without any of these models unless you add new memes.

**`bank.py`** turns the CLIP embeddings into the 562 CLIP-side predicates: for each of the 185
mined concepts and 96 prompt phrases, the cosine of the meme's text and of its image to the
concept direction in a modality-centred CLIP space. It also re-mines the bank from the MAMI
training split when `train --rebuild-bank` is used.

**`induction.py`** learns one formula per query. Step 1 induces the structure greedily from the
training judgments (literals at the 50th, 75th and 90th percentile of each predicate, a pool of
the forty best single literals, conjunctions of up to three, support and precision floors,
clauses added while F0.5 improves). Step 2 keeps the structure and tunes the cuts and clause
weights with a pairwise ranking loss (Adam, cuts clamped to the 2nd to 98th percentile). Three
seeds are tuned and their scores averaged.

**`scoring.py`** evaluates a formula on a predicate frame. `soft` gives the ranking score, a
weighted noisy-OR over clauses of the product of sigmoid literals. `hard` says which clauses
fire and is used only for explanations. `RuleModel` loads a trained model from an artefact
directory, builds the frame of a collection from the caches, scores it and renders the
explanation of a result in words.

**`metrics.py`** computes nDCG@10, MAP, reciprocal rank, precision and recall for one query,
and `evaluate` averages a whole score matrix over random tie-breaking orders, as in the paper.

**`router.py`** embeds a free-text query with all-mpnet-base-v2 and compares it with the
definition and grade-2 criteria of every stored query. It answers with the closest query when
the cosine is at least 0.40 and the margin to the runner-up at least 0.02, and refuses
otherwise. Both thresholds are read from `artifacts/router.json`.

## Setup

Run every command from `model/`:

```
pip install -r requirements.txt
pip install -e src            # or: set PYTHONPATH=src
```

Training, testing and inference on the released collection read the caches under
`dataset/cache/` and the artefacts under `artifacts/`. They need no images and no model call. Training also reads
`dataset/cache/clip_mami_train.npz` (123 MB), which is not in git; `../README.md` says where to get it.

## Train

Induce and tune the twelve formulas from the training judgments on the frozen vocabulary. This
takes a few minutes on a CPU, writes the artefacts and prints the test nDCG@10 at the end:

```
python -m nesyret train --out artifacts_retrained
```

Without `--out` the command overwrites `artifacts/`. `--rebuild-bank` re-mines the concept
bank first, which needs the MAMI training csv under `dataset/MAMI/TRAINING/`. `--no-eval`
skips the evaluation at the end. Induction is deterministic and the tuning seeds are fixed, so
retraining reproduces the released formulas and score.

## Test

Score the 1,000-meme test collection and evaluate against the human judgments. The output is
one row per query and the macro average, with nDCG@10, MAP, implicit-only and explicit-only
nDCG@10, implicit recall at 20, recall at 50 and the number of relevant memes:

```
python -m nesyret test
python -m nesyret test --artifacts artifacts_retrained
python -m nesyret test --out results.json
```

On the released artefacts the macro row is nDCG@10 0.799, MAP 0.548, implicit-only 0.292,
explicit-only 0.791 and implicit recall at 20 0.155, which is the NeSyRet row of the paper's
main table. `--draws` sets the number of tie-breaking orders (default 20).

## Infer

Rank the test collection for a stored query (the flag is named `--clause`) and print the top results, each with the clauses
of the formula it satisfies:

```
python -m nesyret infer --clause Q2 --k 10 --explain
```

Ask in your own words. The router either maps the query to a stored query and ranks, or
refuses:

```
python -m nesyret infer --query "memes telling women to get back in the kitchen" --explain
python -m nesyret infer --query "cats being lazy"
```

Score one new meme for every query. This needs the image and its transcription, downloads the
encoders on first use, and calls the attribute model unless `--attributes` supplies the fifty
answers as a json file:

```
python -m nesyret infer --image path/to/meme.jpg --text "the text on the meme" --backend ollama --explain
python -m nesyret infer --image path/to/meme.jpg --text "the text on the meme" --attributes answers.json --explain
```

## Other commands

Print the trained formulas in words (`--seed` selects one of the three tuned seeds):

```
python -m nesyret formula
```

Rebuild the caches of a collection from the images (captions, CLIP embeddings, attributes).
The attribute step needs a running Ollama with `gemma4:31b`, or `--backend api`:

```
python -m nesyret features --collection mami_test --steps captions,clip,attributes --backend ollama
```

`--collection` accepts `mami_test`, `mami_train_sample` and `mami_train`; `--limit N` stops
after N memes, which is useful for a smoke test.

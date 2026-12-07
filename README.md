# NeSyRet: Explainable Neuro-Symbolic Retrieval and Ranking of Memes by Harm Concept

This repository holds the code, the trained model, the test collection with all its judgments:

> Shivangam Soni, Ashima Sood, Sahil Sharma, Ramesh Narwal and Kushal Kanwar.
> _NeSyRet: Explainable Neuro-Symbolic Retrieval and Ranking of Memes by Harm Concept._
> 49th European Conference on Information Retrieval (ECIR 2027), IR for Good track.

**Content warning.** The collection is about misogynistic memes. The queries, the judging
guideline and some result files quote offensive text.

## What the paper does

A moderator often needs the memes that express one specific harm, for example memes that
portray women as confined to domestic roles, and needs a reason for each result that can be
checked. The paper treats this as a ranking task.

- **Test collection.** Twelve harm-concept queries over the 1,000 test memes of MAMI
  (SemEval-2022 Task 5). Human annotators who never saw a system's output graded 7,130
  query-meme pairs as 0, 1 or 2, and gave every relevant pair an explicit or implicit label.
  A further 6,314 judgments on MAMI training memes are used for training.
- **NeSyRet.** Each meme is described once, at indexing time, with 612 named predicates:
  562 from frozen CLIP embeddings and 50 yes/no attributes that a vision-language model
  answers without seeing any query. Each query is a small logical formula over these
  predicates, learned from the training judgments. The clauses of the formula that a meme
  satisfies explain its score, and ranking needs no model call at query time.

## Main results

Macro averages over the twelve queries on the 1,000-meme test collection.

| System                                   | nDCG@10   | MAP   | implicit-only nDCG@10 |
| ---------------------------------------- | --------- | ----- | --------------------- |
| BM25                                     | 0.283     | 0.116 | 0.006                 |
| CLIP L/14, query to image                | 0.389     | 0.245 | 0.075                 |
| Supervised CLIP head                     | 0.563     | 0.390 | 0.158                 |
| Gemma 4 31B, direct ranking (API)        | 0.730     | 0.557 | 0.341                 |
| Gemma 4 31B, direct ranking (local)      | 0.732     | 0.495 | 0.299                 |
| **NeSyRet**                              | **0.799** | 0.548 | 0.292                 |
| NeSyRet, then Gemma re-orders the top 20 | 0.850     | 0.565 | 0.357                 |

NeSyRet is on par with the 31B vision-language model that ranks the collection directly: the
difference in nDCG@10 is not significant over twelve queries (paired test, p = 0.29), and
NeSyRet is no better for implicit harm. Its advantages are that it makes no model call at query
time and that every score comes with the clauses that produced it. The online appendix gives
the full tables, the paired tests and the tests of the explanations.

## Layout

| Path                 | Content                                                                                                                 |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `model/src/`         | the `nesyret` Python package: feature extraction, training, testing and inference                                       |
| `model/artifacts/`   | the trained model: concept bank, prompt predicates, attribute list, the twelve formulas, router thresholds, test scores |
| `model/dataset/`     | the twelve queries, the judging guideline, the collection, the human judgments and the feature caches                   |
| `model/experiments/` | every baseline, ablation and evaluation of the paper, with the score files and reports behind each table                |

## Quick start

Python 3.11 or later. From the `model/` directory:

```
pip install -r requirements.txt
pip install -e src
python -m nesyret test
```

The last command scores the test collection with the trained formulas and prints nDCG@10 and
the other metrics for each query. The macro row is nDCG@10 0.799 and MAP 0.548, the NeSyRet row
of the paper's main table. It runs on a CPU from the released caches and needs no images.

Rank the collection for one query and show the explanation of each result:

```
python -m nesyret infer --clause Q2 --k 10 --explain
```

`model/README.md` explains the model and every command. `model/src/README.md` describes each
module. `model/experiments/README.md` says how to recompute each table of the paper.

## What is not in the repository

- **The memes.** The images and transcriptions of MAMI belong to its organisers and are
  obtained from them (SemEval-2022 Task 5, Multimedia Automatic Misogyny Identification). Put
  the distribution under `model/dataset/MAMI/`. The collection files here hold the MAMI file
  names and labels without the transcription, and the code fills the text in from the MAMI
  files when it needs it. EXIST 2024 and WBMS, used only in the transfer experiments, are
  obtained from their authors in the same way.
- **One large cache.** `clip_mami_train.npz` holds the CLIP embeddings of the 10,000 MAMI
  training memes (123 MB), which is above the file size limit of git hosting. It is attached to
  the release of this repository (see the Releases page). Put it at
  `model/dataset/cache/clip_mami_train.npz`. Only training needs it; testing and inference do
  not. `model/README.md` also shows how to rebuild it from the MAMI images.
- **Per-judge answer files.** The released judgments are the final grade of each pair, with a
  field that says whether it is a single judgment, an agreement or an adjudication. The
  individual answer files of the judges are not released.

## Citation

```
@inproceedings{soni2027nesyret,
  title     = {{NeSyRet}: Explainable Neuro-Symbolic Retrieval and Ranking of Memes by Harm Concept},
  author    = {Soni, Shivangam and Sood, Ashima and Sharma, Sahil and Narwal, Ramesh and Kanwar, Kushal},
  booktitle = {Advances in Information Retrieval: 49th European Conference on Information Retrieval (ECIR 2027)},
  series    = {Lecture Notes in Computer Science},
  publisher = {Springer},
  year      = {2027},
  note      = {To appear}
}
```

## Licence

The code, the trained artefacts, the queries, the guideline and the judgments are released
under the MIT licence (see `LICENSE`). The MAMI, EXIST and WBMS datasets are not part of this
repository and remain under the terms of their authors.

## Contact

The corresponding authors are [Shivangam Soni](mailto:shivangamsoni99@gamil.com) and [Kushal Kanwar](kushalneo@gamil.com).

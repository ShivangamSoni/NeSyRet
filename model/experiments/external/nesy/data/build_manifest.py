"""
Build the unified dataset manifest for NeSy-MIS.

Combines:
  * Stereotype memes (WBMS): 4 class folders, each with same/different/image
    subsplits. The *filename* is the original caption, but per the design we use
    OCR text (filled later by ocr_text.py); text starts empty here.
  * Non-stereotype (GOAT-Bench harmfulness + offensiveness): parsed from the
    test.jsonl files, which carry pre-extracted OCR text and a binary label.

Non-stereotype is sub-sampled to NON_STEREO_TARGET (=1133) to match the paper's
class balance: take all label==1 (genuinely harmful/offensive) first, then top
up with label==0, deterministically (SEED). Note the GOAT binary label is
irrelevant to our 5-class task -- these are simply "not a misogyny stereotype"
negatives -- so topping up with label==0 is sound.

Finally assigns a stratified 70/15/15 train/val/test split and writes
artifacts/manifest.csv.

Run:  python -m nesy.data.build_manifest
"""
from __future__ import annotations

import json
import random
import re

import pandas as pd
from sklearn.model_selection import train_test_split

from nesy import config

_WS = re.compile(r"\s+")
_EXT_RE = re.compile(r"(\.(jpeg|jpg|png))+$", re.IGNORECASE)


def _clean_text(t: str) -> str:
    if not t:
        return ""
    return _WS.sub(" ", t.replace("\n", " ")).strip()


def _caption_from_path(relpath: str) -> str:
    """The WBMS filename IS the meme's caption; strip extension(s) & underscores."""
    name = _EXT_RE.sub("", relpath.rsplit("/", 1)[-1])
    return _WS.sub(" ", name.replace("_", " ")).strip()


def _scan_stereotype() -> list[dict]:
    rows: list[dict] = []
    for cls, folder in config.STEREO_SOURCES.items():
        for sub in config.STEREO_SUBSPLITS:
            d = config.DATASET_DIR / folder / sub
            if not d.is_dir():
                continue
            files: list = []
            for pat in config.IMAGE_EXTS:
                files.extend(sorted(d.glob(pat)))
            for f in files:
                relp = config.rel(f)
                rows.append(
                    dict(
                        id=f"{cls}__{sub}__{f.stem}",
                        path=relp,
                        label=cls,
                        source=f"wbms_{cls}",
                        subsplit=sub,
                        orig_label=-1,
                        text_ocr="",                       # filled by ocr_text.py
                        text_caption=_caption_from_path(relp),
                    )
                )
    return rows


def _load_non_stereo_pool() -> list[dict]:
    pool: list[dict] = []
    seen: set[str] = set()
    dup = 0
    for source, subdir in config.NON_STEREO_SOURCES:
        base = config.DATASET_DIR / subdir
        jsonl = base / "test.jsonl"
        with open(jsonl, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                d = json.loads(line)
                img_path = base / "images" / d["img"]
                if not img_path.exists():
                    continue
                relp = config.rel(img_path)
                if relp in seen:        # the GOAT jsonl files contain duplicate
                    dup += 1            # entries (harmfulness has 48); keep the
                    continue            # first only, else the same image can be
                seen.add(relp)          # sampled twice and leak across splits.
                txt = _clean_text(d.get("text", ""))
                pool.append(
                    dict(
                        id=f"{source}__{d['id']}",
                        path=relp,
                        label="non_stereotype",
                        source=source,
                        subsplit=source,
                        orig_label=int(d["label"]),
                        text_ocr=txt,        # GOAT jsonl text serves both roles
                        text_caption=txt,    # (no separate caption for these)
                    )
                )
    if dup:
        print(f"  skipped {dup} duplicate non-stereotype jsonl entries (dedup by image)")
    return pool


def _sample_non_stereo(pool: list[dict], target: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    ones = [p for p in pool if p["orig_label"] == 1]
    zeros = [p for p in pool if p["orig_label"] == 0]
    rng.shuffle(ones)
    rng.shuffle(zeros)
    selected = ones[:target]
    if len(selected) < target:
        selected += zeros[: target - len(selected)]
    print(
        f"  non-stereo pool: {len(pool)} (label1={len(ones)}, label0={len(zeros)}) "
        f"-> selected {len(selected)} "
        f"(label1={sum(p['orig_label']==1 for p in selected)}, "
        f"label0={sum(p['orig_label']==0 for p in selected)})"
    )
    return selected


def _assign_split(df: pd.DataFrame, seed: int) -> pd.DataFrame:
    fr = config.SPLIT_FRACS
    idx = df.index.to_numpy()
    y = df["label_idx"].to_numpy()
    # train vs (val+test)
    train_idx, temp_idx = train_test_split(
        idx, test_size=fr["val"] + fr["test"], random_state=seed, stratify=y
    )
    rel_test = fr["test"] / (fr["val"] + fr["test"])
    val_idx, test_idx = train_test_split(
        temp_idx, test_size=rel_test, random_state=seed, stratify=y[temp_idx]
    )
    df["split"] = "train"
    df.loc[val_idx, "split"] = "val"
    df.loc[test_idx, "split"] = "test"
    return df


def build() -> pd.DataFrame:
    print("[build_manifest] scanning stereotype folders ...")
    stereo = _scan_stereotype()
    print(f"  stereotype rows: {len(stereo)}")

    print("[build_manifest] loading non-stereotype pool ...")
    pool = _load_non_stereo_pool()
    non_stereo = _sample_non_stereo(pool, config.NON_STEREO_TARGET, config.SEED)

    rows = stereo + non_stereo
    df = pd.DataFrame(rows)
    before = len(df)
    df = df.drop_duplicates(subset="path", keep="first").reset_index(drop=True)  # safety net
    if len(df) < before:
        print(f"  dropped {before - len(df)} duplicate-path rows (safety dedup)")
    assert df["path"].is_unique, "manifest still has duplicate image paths"
    df["label_idx"] = df["label"].map(config.LABEL_TO_IDX)
    df = df.sample(frac=1.0, random_state=config.SEED).reset_index(drop=True)

    df = _assign_split(df, config.SEED)

    df.to_csv(config.MANIFEST_PATH, index=False)
    print(f"\n[build_manifest] wrote {config.MANIFEST_PATH}  (n={len(df)})")

    # ---- summary ----
    print("\nClass distribution:")
    counts = df["label"].value_counts()
    for name in config.LABELS:
        n = int(counts.get(name, 0))
        print(f"  {config.LABEL_DISPLAY[name]:<16} {n:>5}  ({100*n/len(df):.2f}%)")
    print(f"  {'TOTAL':<16} {len(df):>5}")

    print("\nSplit x class counts:")
    print(
        pd.crosstab(df["split"], df["label"])
        .reindex(index=["train", "val", "test"], columns=config.LABELS, fill_value=0)
    )
    return df


if __name__ == "__main__":
    build()

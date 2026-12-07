"""The concept bank and the CLIP-side predicate columns.

A bank is a set of named concept directions in CLIP space: phrase anchors mined per mining class
from the training memes' text (smoothed log-odds n-grams) and encoded by the CLIP text tower,
unsupervised clusters of the training text embeddings, and unsupervised clusters of the training
image embeddings; the anchors are centred per modality (gap correction) and clustered by k-means
into K named concepts. Each concept gives two predicates per meme: the cosine of its text
embedding and of its image embedding to the concept, in the centred space.

Prompt predicates are phrases written from the clause definitions, encoded like concepts, and
scored the same way (text side and image side).
"""
import json
import re
from collections import Counter

import numpy as np
import pandas as pd

from . import config

TOPM = 40
MIN_MEMBERS = 2
MIN_CLUSTER = 15
NAME_CHARS = 45
_STOP = set("a an the of to in on for and or but with without is are be as at by so you "
            "your my me we they them their he she her his it its this that these those do "
            "does did done not no yes if then when where what who how i am re ve ll nothing "
            "get got go going im dont cant just really means expect when she he aint one "
            "will now here there like want".split())


def _toks(t):
    return [w for w in re.findall(r"[a-z]+", t.lower()) if w not in _STOP and len(w) > 2]


def unit(x):
    return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-8)


class ConceptBank:
    def __init__(self, names, centroids, mu_t, mu_i, cwords, cmix):
        self.names, self.centroids, self.mu_t, self.mu_i, self.cwords, self.cmix = names, centroids, mu_t, mu_i, cwords, cmix

    def to_files(self, npz_path, json_path):
        np.savez(npz_path, centroids=self.centroids, mu_t=self.mu_t, mu_i=self.mu_i, names=np.array(self.names, dtype=object))
        json.dump({"names": self.names, "cmix": self.cmix, "cwords": [sorted(w) for w in self.cwords]}, open(json_path, "w", encoding="utf-8"), indent=1)

    @staticmethod
    def from_files(npz_path, json_path):
        z = np.load(npz_path, allow_pickle=True); meta = json.load(open(json_path, encoding="utf-8"))
        return ConceptBank([str(n) for n in z["names"]], z["centroids"].astype(np.float32), z["mu_t"].astype(np.float32),
                           z["mu_i"].astype(np.float32), [set(w) for w in meta["cwords"]], meta["cmix"])


def split_scores(bank, U, V):
    """Text-side and image-side cosines to every concept, in the gap-centred space."""
    Uc = unit(unit(U) - bank.mu_t); Vc = unit(unit(V) - bank.mu_i)
    return (Uc @ bank.centroids.T).astype(np.float32), (Vc @ bank.centroids.T).astype(np.float32)


def bank_frame(bank, U, V):
    St, Si = split_scores(bank, U, V)
    return pd.DataFrame(np.concatenate([St, Si], 1), columns=[f'concept:"{n}@txt"' for n in bank.names] + [f'concept:"{n}@img"' for n in bank.names])


def prompt_frame(bank, U, V, names, vectors):
    """Prompt predicates from pre-encoded phrase vectors (artefact prompts_clip.npz)."""
    Pc = unit(unit(vectors) - bank.mu_t); Uc, Vc = unit(unit(U) - bank.mu_t), unit(unit(V) - bank.mu_i)
    St, Si = (Uc @ Pc.T).astype(np.float32), (Vc @ Pc.T).astype(np.float32)
    return pd.DataFrame(np.concatenate([St, Si], 1), columns=[f'concept:"{n}@txt"' for n in names] + [f'concept:"{n}@img"' for n in names])


def encode_prompts(prompts):
    """{clause: [phrase, ...]} -> (names 'Qn:phrase', CLIP text vectors)."""
    from .clip import encode_texts
    names, texts = [], []
    for q, ps in prompts.items():
        for p in ps:
            names.append(f"{q}:{p}"); texts.append(p)
    return names, encode_texts(texts)


# ---------------------------------------------------------------- mining a new bank
def mine_class_phrases(texts, is_class, k, alpha=0.5):
    """Top-k n-grams most associated with the class versus the rest (smoothed log-odds on document presence)."""
    from sklearn.feature_extraction.text import CountVectorizer
    vec = CountVectorizer(ngram_range=(1, 3), min_df=3, stop_words="english", lowercase=True, binary=True)
    X = vec.fit_transform(texts); terms = vec.get_feature_names_out()
    nc, nr = int(is_class.sum()), int((~is_class).sum())
    cc = np.asarray(X[is_class].sum(axis=0)).ravel(); cr = np.asarray(X[~is_class].sum(axis=0)).ravel()
    logodds = np.log((cc + alpha) / (nc - cc + alpha)) - np.log((cr + alpha) / (nr - cr + alpha))
    order = np.argsort(-logodds)
    top = sorted(order[: 3 * k], key=lambda i: (-logodds[i], -len(terms[i].split())))[:k]
    return [str(terms[i]) for i in top]


def build_bank(texts, label_sets, U, V, classes=config.MINING_CLASSES, k=config.BANK_K, seed=config.BANK_SEED, lex=config.BANK_LEX,
               n_img=None, n_ex=None, log=print):
    """Mine a bank from the training memes. texts: mining text per meme (transcription | caption); label_sets: the set of
    mining classes each meme belongs to; U, V: its text and image embeddings. Returns (bank, phrases per class)."""
    from sklearn.cluster import KMeans
    from .clip import encode_texts
    n_img = n_img or max(80, k); n_ex = n_ex or max(120, int(1.5 * k))
    labels = np.array([[c in s for c in classes] for s in label_sets], bool)
    phrases_by_class = {c: mine_class_phrases(texts, labels[:, j], k=lex) for j, c in enumerate(classes)}
    for c in classes:
        log(f"  [bank] {c:16s} n={int(labels[:, classes.index(c)].sum()):5d}  phrases: {phrases_by_class[c][:6]}")
    phrases = []
    for c in classes:
        for p in phrases_by_class[c]:
            if p not in phrases:
                phrases.append(p)
    U = unit(U.astype(np.float32)); V = unit(V.astype(np.float32))
    # text anchors: mined phrases and caption-cluster exemplars, with their display text
    spec_vecs, spec_text = [], []
    ph_emb = encode_texts(phrases)
    for j, p in enumerate(phrases):
        spec_vecs.append(ph_emb[j]); spec_text.append(p)
    km = KMeans(n_clusters=n_ex, random_state=seed, n_init=4).fit(U)
    sizes = np.bincount(km.labels_, minlength=n_ex)
    for c in range(n_ex):
        if sizes[c] < MIN_CLUSTER:
            continue
        cen = km.cluster_centers_[c]; cen = cen / (np.linalg.norm(cen) + 1e-8); sc = U @ cen
        medoid = int(np.argmax(sc * (km.labels_ == c)))
        spec_vecs.append(cen.astype(np.float32)); spec_text.append(str(texts[medoid])[:NAME_CHARS].encode("ascii", "replace").decode())
    Tvec = unit(np.stack(spec_vecs).astype(np.float32))
    ik = KMeans(n_clusters=min(n_img, len(V)), random_state=seed, n_init=6).fit(V)
    Ivec = unit(ik.cluster_centers_.astype(np.float32))
    mu_t, mu_i = Tvec.mean(0), Ivec.mean(0)
    Tc = unit(Tvec - mu_t); Ic = unit(Ivec - mu_i); Vc = unit(V - mu_i)
    A = np.concatenate([Tc, Ic], 0); is_img = np.array([False] * len(Tc) + [True] * len(Ic)); phr = spec_text + [""] * len(Ic)
    km = KMeans(n_clusters=min(k, len(A)), random_state=seed, n_init=10).fit(A)
    names, cens, cwords, cmix, used = [], [], [], [], set()
    for c in range(km.n_clusters):
        idx = np.where(km.labels_ == c)[0]
        if len(idx) < MIN_MEMBERS:
            continue
        cen = unit(km.cluster_centers_[c]); words = Counter()
        for i in idx:
            words.update(set(_toks(phr[i])))
        if not words:                                   # pure-image concept: named from the memes it fires on
            sc = Vc @ cen
            for i in np.argsort(-sc)[:TOPM]:
                words.update(set(_toks(texts[i])))
        nw = [w for w, _ in sorted(words.items(), key=lambda kv: (-kv[1], kv[0]))[:3]]
        base = "-".join(nw) or "scene"; nm, t = base, 2
        while nm in used:
            nm = f"{base}-{t}"; t += 1
        used.add(nm); names.append(nm); cens.append(cen.astype(np.float32)); cwords.append(set(nw))
        cmix.append((int((~is_img[idx]).sum()), int(is_img[idx].sum())))
    log(f"[bank] {len(names)} concepts ({sum(1 for m in cmix if m[0] == 0)} image-only) from {len(Tc)} text and {len(Ic)} image anchors")
    return ConceptBank(names, np.stack(cens), mu_t.astype(np.float32), mu_i.astype(np.float32), cwords, cmix), phrases_by_class

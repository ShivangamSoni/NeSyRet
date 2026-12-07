"""Text normaliser applied to every system's text field (decision D-018).

Removes meme-site watermarks that OCR and MAMI's transcriptions carry
("imgflip.com", "quickmeme com", "memegenerator.net", "BestDemotivationalPosters.com").
They are source artefacts, not content: in MAMI train they occur in 23% of
misogynous and 13% of non-misogynous memes, and an unfiltered concept bank spent
10 of 30 concepts on them. Under text parity the same normaliser is applied to
the transcription seen by every baseline, to the mining texts of the concept
bank, and to WBMS OCR, so no system gains or loses evidence relative to another.

The stoplist was mined from the data on 2026-09-06 (notes/log.md): every
domain-like string with >= 5 occurrences across MAMI and WBMS OCR, plus the bare
site names and their common OCR misreadings. Ordinary words that happen to be
platform names (facebook, twitter, reddit, troll, via, posted) are kept: they can
be content, and their bare form is not label-skewed.

    python code/features/textnorm.py      # report how many texts change, with examples
"""
import re

SITES = [
    "imgflip", "imgilip", "mgflip", "imglip", "quickmeme", "memecenter", "memegenerator",
    "megenerator", "memeful", "memecrunch", "makeameme", "motifake", "ifunny",
    "9gag", "99gap", "memebase", "weknowmemes", "cheezburger", "icanhascheezburger",
    "icanhascheezeurger", "memeshappen", "frabz", "jokideo", "starecat", "fakeposters",
    "bestdemotivationalposters", "demotivationalposters", "verydemotivational", "demotivational",
    "motivateusnot", "motivatedphotos", "mematic", "memrity", "imgur", "memejelly", "sickipedia",
    "searchquotes", "dumpaday", "funnybeing", "gifsec", "lolsotrue", "ragestache",
]
# "<word>.<tld>" or "<word> <tld>" for the TLDs that never form English words in these texts
_DOMAIN = re.compile(r"\b[a-z0-9]+\s*[.\s]\s*(?:com|net|org|io)\b", re.I)
_DOTCO = re.compile(r"\b[a-z0-9]+\.co\b", re.I)
_SITE = re.compile(r"\b(?:" + "|".join(sorted(SITES, key=len, reverse=True)) + r")\b", re.I)
_WWW = re.compile(r"\bwww\b|\bhttps?\b", re.I)
_LEFTOVER = re.compile(r"(?<![a-z])(?:com|net|org)(?![a-z])", re.I)     # a TLD orphaned by OCR spacing
_WS = re.compile(r"\s+")


def normalize(text: str) -> str:
    if not text:
        return ""
    t = _DOMAIN.sub(" ", text)
    t = _DOTCO.sub(" ", t)
    t = _SITE.sub(" ", t)
    t = _WWW.sub(" ", t)
    t = _LEFTOVER.sub(" ", t)
    return _WS.sub(" ", t).strip()


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import collections_ as C
    for coll, fields in (("mami_test", ["text"]), ("mami_train", ["text"]), ("wbms", ["text_ocr"])):
        rows = C.load(coll)
        for f in fields:
            raw = [r[f] for r in rows]
            norm = [normalize(x) for x in raw]
            changed = [(a, b) for a, b in zip(raw, norm) if a != b]
            emptied = sum(1 for b in norm if not b)
            print(f"{coll}.{f}: {len(changed)}/{len(raw)} changed ({len(changed) / len(raw):.1%}); now empty: {emptied}")
            for a, b in changed[:4]:
                print(f"   {a[:90]!r}\n   -> {b[:90]!r}")

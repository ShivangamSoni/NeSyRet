"""Text normaliser applied to every meme transcription before it is embedded or mined.

Removes meme-site watermarks that OCR and transcriptions carry ("imgflip.com", "quickmeme com",
"memegenerator.net"). They are source artefacts, not content: in MAMI train they occur in 23% of
misogynous and 13% of non-misogynous memes, and an unfiltered concept bank spends a third of
its concepts on them. The stoplist was mined from the data: every domain-like string with at
least five occurrences, plus the bare site names and their common OCR misreadings. Ordinary
words that happen to be platform names (facebook, twitter, reddit, troll, via) are kept.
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
_DOMAIN = re.compile(r"\b[a-z0-9]+\s*[.\s]\s*(?:com|net|org|io)\b", re.I)
_DOTCO = re.compile(r"\b[a-z0-9]+\.co\b", re.I)
_SITE = re.compile(r"\b(?:" + "|".join(sorted(SITES, key=len, reverse=True)) + r")\b", re.I)
_WWW = re.compile(r"\bwww\b|\bhttps?\b", re.I)
_LEFTOVER = re.compile(r"(?<![a-z])(?:com|net|org)(?![a-z])", re.I)
_WS = re.compile(r"\s+")


def normalize(text):
    if not text:
        return ""
    t = _DOMAIN.sub(" ", text)
    t = _DOTCO.sub(" ", t)
    t = _SITE.sub(" ", t)
    t = _WWW.sub(" ", t)
    t = _LEFTOVER.sub(" ", t)
    return _WS.sub(" ", t).strip()

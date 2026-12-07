"""Grounded neuro-symbolic retrieval of implicitly harmful memes.

Perception is paid once per meme into named predicates (CLIP-space concepts and prompt phrases,
plus descriptive attributes a vision-language model answers without seeing any clause); each
policy clause is one induced logical formula over them, evaluated softly to rank and read off
hard to explain. See `python -m nesyret --help`.
"""
from . import config  # noqa: F401

__version__ = "1.0"

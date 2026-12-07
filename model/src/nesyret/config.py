"""Paths and constants of the grounded neuro-symbolic retrieval model.

Everything is resolved relative to the model/ directory (the parent of src/). Environment
variables override the data locations:

    NESYRET_DATASET    the dataset directory           (default model/dataset)
    NESYRET_CACHE      feature caches                  (default <dataset>/cache)
    NESYRET_ARTIFACTS  the trained model's artefacts   (default model/artifacts)
    NESYRET_MAMI       the MAMI distribution           (default <dataset>/MAMI)
    OLLAMA_URL         a local Ollama server for the attribute model (default http://localhost:11434)
"""
import os

SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.dirname(SRC_DIR)
DATASET = os.environ.get("NESYRET_DATASET", os.path.join(MODEL_DIR, "dataset"))
CACHE = os.environ.get("NESYRET_CACHE", os.path.join(DATASET, "cache"))
ARTIFACTS = os.environ.get("NESYRET_ARTIFACTS", os.path.join(MODEL_DIR, "artifacts"))
MAMI = os.environ.get("NESYRET_MAMI", os.path.join(DATASET, "MAMI"))

QUERIES = [f"Q{i}" for i in range(1, 13)]

# perception layer
CLIP_MODEL = "openai/clip-vit-large-patch14"
BLIP_MODEL = "Salesforce/blip-image-captioning-large"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = "gemma4:31b"
API_MODEL = "gemma-4-31b-it"

# concept bank (mined once from the MAMI training split)
BANK_K = 200             # k-means clusters; the reported bank has 185 non-empty concepts
BANK_SEED = 42
BANK_LEX = 40            # mined phrases per mining class
MINING_CLASSES = ["shaming", "stereotype", "objectification", "violence", "misogynous"] + QUERIES

# rule induction and ranking tuning
WIDTH = (5, 4)           # clauses per formula, literals per clause (the inducer enumerates up to three)
MIN_SUPPORT = 5          # training memes a clause must cover
TAU = 0.1                # temperature of the soft literal
STEPS = 300              # tuning steps
SEEDS = (0, 1, 2)        # tuning seeds; scores are their mean, no seed is selected
CUT_BOUNDS = (0.02, 0.98)  # tuned cuts stay inside these quantiles of the training rows

# evaluation
DRAWS = 20               # random tie-breaking orders averaged per metric

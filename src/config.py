"""Bornes du laboratoire et chemins indépendants du dossier courant."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "data" / "results"
DATASETS = ROOT / "data" / "datasets"
TOY_BITS = (16, 24, 32, 40, 48, 64)
REFERENCE_BITS = 2048
PUBLIC_EXPONENT = 65537
MAX_MESSAGE_BYTES = 256
MAX_TRIALS = 20
MAX_GENERATION_ATTEMPTS = 512
CLOSE_DISTANCE = 32

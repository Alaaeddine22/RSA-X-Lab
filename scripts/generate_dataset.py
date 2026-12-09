"""Crée un corpus public de clés synthétiques pour les tailles pédagogiques."""

import argparse
from random import Random

from src.config import DATASETS, TOY_BITS
from src.models import Scenario
from src.reporting.exporter import json_text, write_text
from src.rsa.keygen import generate_toy


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=314159)
    args = parser.parse_args()
    rng = Random(args.seed)
    records = []
    for scenario in (Scenario.SMALL_MODULUS, Scenario.CLOSE_PRIMES, Scenario.SHARED_PRIME):
        for bits in TOY_BITS:
            keys = generate_toy(scenario, bits, choose=rng.randrange)
            records.append(
                {
                    "scenario": scenario,
                    "bits": bits,
                    "public_keys": [key.public.as_dict() for key in keys],
                }
            )
    write_text(DATASETS / "public_corpus.json", json_text({"seed": args.seed, "groups": records}))
    print(f"{len(records)} groupes publics générés.")


if __name__ == "__main__":
    main()

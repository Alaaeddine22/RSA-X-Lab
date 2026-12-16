"""Supervised worker for the tiny classroom search."""

import json
import sys
from dataclasses import asdict

from src.classroom_factorization import Method, factor_classroom


def main():
    method, modulus, other, limit = sys.argv[1:]
    result = factor_classroom(
        Method(method), int(modulus), peer=int(other) if other else None, limit=int(limit)
    )
    print(json.dumps(asdict(result)))


if __name__ == "__main__":
    main()

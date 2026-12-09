"""Exécute les contrôles de qualité avec le même interpréteur Python."""

import subprocess
import sys

CHECKS = (
    ("ruff", "check", "."),
    ("ruff", "format", "--check", "."),
    ("pip", "check"),
    ("pytest", "-v", "--cov=src", "--cov-report=term-missing"),
)


def main() -> None:
    results = [subprocess.run([sys.executable, "-m", *check], check=False) for check in CHECKS]
    if any(result.returncode for result in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

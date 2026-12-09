"""Alimente le rapport et les diapositives à partir du benchmark publié."""

import csv
import json
from pathlib import Path
from statistics import median

from src.config import RESULTS, ROOT
from src.reporting.exporter import write_text

SCENARIOS = {
    "SMALL_MODULUS": "Petit module",
    "CLOSE_PRIMES": "Premiers proches",
    "SHARED_PRIME": "Premier réutilisé",
    "SECURE_REFERENCE": "Référence OAEP",
}


def read_rows(name: str) -> list[dict[str, str]]:
    with (RESULTS / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    observations = read_rows("benchmark.csv")
    group_stats = read_rows("summary.csv")
    metadata = json.loads((RESULTS / "metadata.json").read_text(encoding="utf-8"))
    successful = sum(row["success"] == "True" for row in observations)
    timeouts = sum(row["timeout"] == "True" for row in observations)
    rows = []
    for scenario, label in SCENARIOS.items():
        selected = [row for row in observations if row["scenario"] == scenario]
        if not selected:
            continue
        reference = scenario == "SECURE_REFERENCE"
        medians = []
        for operation in ("KEY_GENERATION", "ENCRYPTION", "DECRYPTION", "ROUND_TRIP"):
            durations = [
                int(row["elapsed_ns"]) for row in selected if row["operation"] == operation
            ]
            medians.append(f"{median(durations) / 1_000_000:.3f}" if durations else "--")
        rows.append(
            f"{label} & {'2048' if reference else '16 à 64'} & {len(selected)} & "
            + " & ".join(medians)
            + r" \\"
        )

    plots = []
    for scenario, label in SCENARIOS.items():
        points = sorted(
            (int(row["modulus_bits"]), float(row["median_ns"]) / 1000)
            for row in group_stats
            if row["scenario"] == scenario and row["operation"] == "LOCAL_AUDIT"
        )
        if points:
            coordinates = " ".join(f"({bits},{elapsed:.3f})" for bits, elapsed in points)
            plots.extend(
                [rf"\addplot+ coordinates {{{coordinates}}};", rf"\addlegendentry{{{label}}}"]
            )

    text = "\n".join(
        [
            f"\\newcommand{{\\MeasureCount}}{{{len(observations)}}}",
            f"\\newcommand{{\\ValidatedCount}}{{{successful}}}",
            f"\\newcommand{{\\BudgetCount}}{{{timeouts}}}",
            f"\\newcommand{{\\CryptanalysisCount}}{{{metadata.get('cryptanalysis_runs', 0)}}}",
            "\\newcommand{\\ResultRows}{%",
            *rows,
            "}",
            "\\newcommand{\\AuditPlots}{%",
            *plots,
            "}",
            "",
        ]
    )
    destination: Path = ROOT / "docs" / "report" / "results.tex"
    write_text(destination, text)
    print(destination)


if __name__ == "__main__":
    main()

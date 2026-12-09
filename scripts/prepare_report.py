"""Alimente le rapport et les diapositives à partir du benchmark publié."""

import csv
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
    successful = sum(row["success"] == "True" for row in observations)
    timeouts = sum(row["timeout"] == "True" for row in observations)
    rows = []
    for scenario, label in SCENARIOS.items():
        selected = [row for row in observations if row["scenario"] == scenario]
        if not selected:
            continue
        reference = scenario == "SECURE_REFERENCE"
        generation = [
            int(row["elapsed_ns"]) for row in selected if row["operation"] == "KEY_GENERATION"
        ]
        round_trip = [
            int(row["elapsed_ns"]) for row in selected if row["operation"] == "ROUND_TRIP"
        ]
        round_trip_ms = f"{median(round_trip) / 1_000_000:.3f}" if round_trip else "--"
        rows.append(
            f"{label} & {'2048' if reference else '16 à 64'} & {len(selected)} "
            f"& {median(generation) / 1_000_000:.3f} & {round_trip_ms} " + r"\\"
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

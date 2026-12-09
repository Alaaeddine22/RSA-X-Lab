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
    demo_stats = (
        read_rows("demonstrations.csv") if (RESULTS / "demonstrations.csv").is_file() else []
    )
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

    demo_rows = []
    for scenario, label in (
        ("DIVISION", "Divisions de 221"),
        ("FERMAT_NEAR", "Fermat, distance 4"),
        ("FERMAT_WIDE", "Fermat, distance 12"),
        ("EUCLID_SHARED", "Euclide, facteur commun"),
        ("EUCLID_COPRIME", "Euclide, paire copremière"),
        ("RSA_VECTOR", "Vecteur RSA"),
    ):
        completed = [
            row
            for row in demo_stats
            if row["experiment_id"].rsplit("-", 1)[0] == scenario and row["success"] == "True"
        ]
        if completed:
            med_us = median(int(row["elapsed_ns"]) for row in completed) / 1000
            steps = median(int(row["iterations"]) for row in completed)
            demo_rows.append(f"{label} & {len(completed)} & {steps:g} & {med_us:.3f} " + r"\\")

    text = "\n".join(
        [
            f"\\newcommand{{\\MeasureCount}}{{{len(observations)}}}",
            f"\\newcommand{{\\DemoCount}}{{{len(demo_stats)}}}",
            "\\newcommand{\\DemoRows}{%",
            *demo_rows,
            "}",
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

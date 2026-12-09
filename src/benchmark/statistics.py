"""Statistiques descriptives regroupées par opération, scénario et taille."""

from collections import defaultdict
from dataclasses import dataclass
from math import ceil
from statistics import mean, median, stdev

from src.models import BenchmarkResult, Operation, Scenario


@dataclass(frozen=True, slots=True)
class Summary:
    scenario: Scenario
    operation: Operation
    modulus_bits: int
    count: int
    mean_ns: float
    median_ns: float
    min_ns: int
    max_ns: int
    stdev_ns: float
    p95_ns: int
    success_rate: float
    timeouts: int


def summarize(rows: list[BenchmarkResult]) -> list[Summary]:
    groups = defaultdict(list)
    for row in rows:
        groups[row.scenario, row.operation, row.modulus_bits].append(row)
    output = []
    for (scenario, operation, bits), group in sorted(groups.items()):
        durations = sorted(row.elapsed_ns for row in group)
        size = len(group)
        output.append(
            Summary(
                scenario,
                operation,
                bits,
                size,
                mean(durations),
                median(durations),
                durations[0],
                durations[-1],
                stdev(durations) if size > 1 else 0.0,
                durations[ceil(size * 0.95) - 1],
                mean(row.success for row in group),
                sum(row.timeout for row in group),
            )
        )
    return output

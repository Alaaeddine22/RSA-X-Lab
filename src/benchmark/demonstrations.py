"""Collecte séparée des expériences arithmétiques du catalogue fixe."""

from dataclasses import dataclass

from src.execution import ExecutionStatus
from src.lab import run_demo
from src.lessons import LESSONS, Lesson


@dataclass(frozen=True, slots=True)
class DemoObservation:
    experiment_id: str
    operation: str
    scenario: str
    modulus_bits: int
    prime_distance: int | None
    elapsed_ns: int | None
    wall_ns: int
    iterations: int | None
    status: ExecutionStatus
    success: bool
    deadline_ms: int
    iteration_limit: int


def collect_demonstrations(
    trials: int,
    *,
    deadline_ms: int,
    iteration_limit: int,
) -> list[DemoObservation]:
    if type(trials) is not int or not 1 <= trials <= 20:
        raise ValueError("Les répétitions doivent être comprises entre 1 et 20.")
    rows = []
    for lesson in Lesson:
        spec = LESSONS[lesson]
        for repetition in range(1, trials + 1):
            result = run_demo(lesson, deadline_ms=deadline_ms, iteration_limit=iteration_limit)
            trace = result.trace
            rows.append(
                DemoObservation(
                    f"{lesson}-{repetition:02}",
                    spec.operation,
                    spec.label,
                    spec.bits,
                    spec.prime_distance,
                    trace.duration_ns if trace else None,
                    result.wall_ns,
                    len(trace.steps) if trace else None,
                    result.status,
                    bool(trace and trace.valid),
                    deadline_ms,
                    iteration_limit,
                )
            )
    return rows

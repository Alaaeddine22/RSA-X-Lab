"""Lancement local supervisé du moteur Aer."""

import json
import sys

from src.execution import ExecutionStatus, run_process
from src.quantum.models import PHASE_QUBITS, SimulationConfig, SimulationResult


def simulate(config: SimulationConfig) -> SimulationResult:
    process = run_process(
        (
            sys.executable,
            "-m",
            "src.quantum.worker",
            config.example.value,
            str(config.shots),
            "modular" if config.modular else "cycle",
        ),
        deadline_ms=config.deadline_ms,
    )
    if process.status is not ExecutionStatus.COMPLETED:
        return SimulationResult(process.status, {}, process.wall_ns, error=process.error)
    try:
        reply = json.loads(process.output)
        counts = reply["counts"]
        elapsed_ns, cpu_ns = reply["elapsed_ns"], reply["cpu_ns"]
        if (
            not isinstance(counts, dict)
            or any(
                len(bits) != PHASE_QUBITS
                or set(bits) - {"0", "1"}
                or type(value) is not int
                or value <= 0
                for bits, value in counts.items()
            )
            or sum(counts.values()) != config.shots
            or any(type(value) is not int or value < 0 for value in (elapsed_ns, cpu_ns))
        ):
            raise ValueError("Réponse invalide.")
    except (ValueError, KeyError, TypeError):
        return SimulationResult(
            ExecutionStatus.ERROR, {}, process.wall_ns, error="Réponse Aer invalide."
        )
    return SimulationResult(ExecutionStatus.COMPLETED, counts, process.wall_ns, elapsed_ns, cpu_ns)

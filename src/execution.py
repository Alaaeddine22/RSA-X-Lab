"""Supervision temporelle des processus du laboratoire."""

import subprocess
from dataclasses import dataclass
from enum import StrEnum
from time import perf_counter_ns

from src.config import ROOT

MAX_DEADLINE_MS = 120_000


class ExecutionStatus(StrEnum):
    COMPLETED = "COMPLETED"
    DEADLINE = "DEADLINE"
    ITERATION_LIMIT = "ITERATION_LIMIT"
    ERROR = "ERROR"


@dataclass(frozen=True, slots=True)
class ProcessResult:
    status: ExecutionStatus
    wall_ns: int
    output: str = ""
    error: str = ""


def run_process(command: tuple[str, ...], *, deadline_ms: int) -> ProcessResult:
    """Attend le processus. subprocess.run le tue et attend sa fin au délai."""
    if type(deadline_ms) is not int or not 1 <= deadline_ms <= MAX_DEADLINE_MS:
        raise ValueError(f"Le délai doit être compris entre 1 et {MAX_DEADLINE_MS} ms.")
    start = perf_counter_ns()
    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            timeout=deadline_ms / 1000,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except subprocess.TimeoutExpired:
        return ProcessResult(
            ExecutionStatus.DEADLINE,
            perf_counter_ns() - start,
            error="Délai atteint. Le processus de calcul a été arrêté.",
        )
    except OSError:
        return ProcessResult(
            ExecutionStatus.ERROR,
            perf_counter_ns() - start,
            error="Impossible de démarrer le processus de calcul.",
        )
    elapsed = perf_counter_ns() - start
    if result.returncode:
        return ProcessResult(
            ExecutionStatus.ERROR, elapsed, error=f"Calcul en échec (code {result.returncode})."
        )
    return ProcessResult(ExecutionStatus.COMPLETED, elapsed, output=result.stdout)

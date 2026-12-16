"""Supervision temporelle des processus du laboratoire."""

import os
import signal
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from enum import StrEnum
from time import perf_counter_ns

from src.config import ROOT

MAX_DEADLINE_MS = 120_000

# Sous Windows, la commande attend que le processus relais ait rejoint son Job Object.
_WINDOWS_GATE = """
import subprocess
import sys

if sys.stdin.read(1) == "1":
    raise SystemExit(subprocess.call(sys.argv[1:], stdin=subprocess.DEVNULL))
"""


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


@contextmanager
def _process_tree(command: tuple[str, ...]) -> Iterator[tuple[subprocess.Popen[str], str | None]]:
    windows = os.name == "nt"
    argv = (sys.executable, "-I", "-S", "-c", _WINDOWS_GATE, *command) if windows else command
    with subprocess.Popen(
        argv,
        cwd=ROOT,
        stdin=subprocess.PIPE if windows else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        start_new_session=not windows,
    ) as process:
        if windows:
            from src.windows_job import kill_on_close_job

            with kill_on_close_job(process.pid):
                yield process, "1"
        else:
            try:
                yield process, None
            finally:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)


def run_process(command: tuple[str, ...], *, deadline_ms: int) -> ProcessResult:
    """Interrompt le groupe de calcul et attend la fin du processus direct."""
    if type(deadline_ms) is not int or not 1 <= deadline_ms <= MAX_DEADLINE_MS:
        raise ValueError(f"Le délai doit être compris entre 1 et {MAX_DEADLINE_MS} ms.")
    start = perf_counter_ns()
    try:
        with _process_tree(command) as (process, release):
            output, _ = process.communicate(input=release, timeout=deadline_ms / 1000)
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
            error="Impossible de démarrer ou de confiner le processus de calcul.",
        )
    elapsed = perf_counter_ns() - start
    if process.returncode:
        return ProcessResult(
            ExecutionStatus.ERROR, elapsed, error=f"Calcul en échec (code {process.returncode})."
        )
    return ProcessResult(ExecutionStatus.COMPLETED, elapsed, output=output)

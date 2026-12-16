"""Lance une démonstration du catalogue dans un processus supervisé."""

import json
import sys
from dataclasses import dataclass

from src.arithmetic import ArithmeticChecks
from src.execution import ExecutionStatus, run_process
from src.lessons import Lesson, LessonTrace, validate_lesson


@dataclass(frozen=True, slots=True)
class DemoResult:
    status: ExecutionStatus
    wall_ns: int
    trace: LessonTrace | None = None
    error: str = ""


def run_demo(lesson: Lesson, *, deadline_ms: int, iteration_limit: int) -> DemoResult:
    validate_lesson(lesson, iteration_limit)
    result = run_process(
        (
            sys.executable,
            "-X",
            "utf8",
            "-m",
            "src.lesson_worker",
            lesson.value,
            str(iteration_limit),
        ),
        deadline_ms=deadline_ms,
    )
    if result.status is not ExecutionStatus.COMPLETED:
        return DemoResult(result.status, result.wall_ns, error=result.error)
    try:
        payload = json.loads(result.output)
        trace = LessonTrace(
            tuple(payload["steps"]),
            payload["duration_ns"],
            ExecutionStatus(payload["status"]),
            payload["valid"],
            ArithmeticChecks(**payload["checks"]) if payload.get("checks") is not None else None,
        )
    except (ValueError, KeyError, TypeError):
        return DemoResult(
            ExecutionStatus.ERROR, result.wall_ns, error="Résultat du calcul illisible."
        )
    return DemoResult(trace.status, result.wall_ns, trace)

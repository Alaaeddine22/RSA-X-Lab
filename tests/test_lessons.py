import sys

import pytest

from src.execution import ExecutionStatus, ProcessResult, run_process
from src.lab import run_demo
from src.lessons import LESSONS, Lesson, trace_lesson


@pytest.mark.parametrize(
    ("lesson", "count", "last"),
    [
        (Lesson.DIVISION, 3, "221 = 17 × 13 + 0"),
        (Lesson.FERMAT_NEAR, 2, "15² − 2² = 221"),
        (Lesson.FERMAT_WIDE, 2, "17² − 6² = 253"),
        (Lesson.EUCLID_SHARED, 3, "11"),
        (Lesson.EUCLID_COPRIME, 6, "1"),
        (Lesson.RSA_VECTOR, 3, "42"),
    ],
)
def test_trace_is_exact(lesson, count, last):
    result = trace_lesson(lesson, iteration_limit=16)
    assert result.status is ExecutionStatus.COMPLETED and result.valid
    assert len(result.steps) == count and last in result.steps[-1]
    assert result.duration_ns >= 0


def test_factor_distance_is_known_before_the_check():
    assert LESSONS[Lesson.FERMAT_NEAR].prime_distance == 4
    assert LESSONS[Lesson.FERMAT_WIDE].prime_distance == 12


@pytest.mark.parametrize("lesson", list(Lesson))
def test_iteration_budget_stops_after_one_step(lesson):
    result = trace_lesson(lesson, iteration_limit=1)
    assert result.status is ExecutionStatus.ITERATION_LIMIT
    assert len(result.steps) == 1 and not result.valid


@pytest.mark.parametrize("limit", [True, 0, 33])
def test_invalid_iteration_budget(limit):
    with pytest.raises(ValueError, match="plafond"):
        trace_lesson(Lesson.DIVISION, iteration_limit=limit)


def test_unknown_example_is_rejected():
    with pytest.raises(ValueError, match="exemple fixe"):
        trace_lesson("external input", iteration_limit=3)


def test_supervised_demo_returns_partial_trace_at_iteration_limit():
    result = run_demo(Lesson.DIVISION, deadline_ms=10000, iteration_limit=2)
    assert result.status is ExecutionStatus.ITERATION_LIMIT
    assert len(result.trace.steps) == 2


def test_supervised_demo_reports_deadline(monkeypatch):
    monkeypatch.setattr(
        "src.lab.run_process",
        lambda *_args, **_kwargs: ProcessResult(ExecutionStatus.DEADLINE, 5, error="deadline"),
    )
    result = run_demo(Lesson.DIVISION, deadline_ms=1000, iteration_limit=3)
    assert result.status is ExecutionStatus.DEADLINE and result.trace is None


def test_corrupt_worker_reply_is_an_error(monkeypatch):
    monkeypatch.setattr(
        "src.lab.run_process",
        lambda *_args, **_kwargs: ProcessResult(ExecutionStatus.COMPLETED, 5, output="bad json"),
    )
    result = run_demo(Lesson.DIVISION, deadline_ms=1000, iteration_limit=3)
    assert result.status is ExecutionStatus.ERROR and result.trace is None


def test_deadline_reaps_the_worker_before_completion(tmp_path):
    started, completed = (tmp_path / "started", tmp_path / "completed")
    code = (
        "from pathlib import Path; from time import sleep; import sys; "
        "Path(sys.argv[1]).touch(); sleep(10); Path(sys.argv[2]).touch()"
    )
    result = run_process(
        (sys.executable, "-c", code, str(started), str(completed)), deadline_ms=1500
    )
    assert result.status is ExecutionStatus.DEADLINE
    assert started.exists() and not completed.exists()
    assert result.wall_ns < 9_000_000_000


def test_process_reports_invalid_deadline_and_errors(tmp_path):
    with pytest.raises(ValueError, match="délai"):
        run_process((sys.executable, "-V"), deadline_ms=0)
    assert (
        run_process((str(tmp_path / "missing"),), deadline_ms=500).status is ExecutionStatus.ERROR
    )
    assert (
        run_process((sys.executable, "-c", "raise SystemExit(4)"), deadline_ms=1000).status
        is ExecutionStatus.ERROR
    )

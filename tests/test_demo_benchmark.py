import subprocess
import sys
from dataclasses import asdict

import pytest

from src.benchmark.demonstrations import DemoObservation, collect_demonstrations
from src.execution import ExecutionStatus
from src.lab import DemoResult
from src.lessons import Lesson, LessonTrace
from src.reporting.exporter import csv_text, json_text


def test_collection_preserves_incomplete_observations(monkeypatch):
    def example(lesson, **_limits):
        if lesson is Lesson.DIVISION:
            return DemoResult(ExecutionStatus.DEADLINE, 500)
        return DemoResult(
            ExecutionStatus.COMPLETED,
            500,
            LessonTrace(("vérifié",), 12, ExecutionStatus.COMPLETED, True),
        )

    monkeypatch.setattr("src.benchmark.demonstrations.run_demo", example)
    rows = collect_demonstrations(1, deadline_ms=100, iteration_limit=3)
    assert len(rows) == 6
    stopped = rows[0]
    assert stopped.elapsed_ns is None and stopped.iterations is None and not stopped.success
    assert all(row.elapsed_ns == 12 and row.iterations == 1 for row in rows[1:])
    records = [asdict(row) for row in rows]
    assert "DEADLINE" in json_text(records)
    assert "iterations,status" in csv_text(records, tuple(DemoObservation.__dataclass_fields__))


def test_collection_rejects_invalid_repetitions():
    with pytest.raises(ValueError, match="répétitions"):
        collect_demonstrations(0, deadline_ms=1000, iteration_limit=3)


def test_batch_timeout_leaves_published_files_untouched(tmp_path):
    path = tmp_path / "benchmark.json"
    path.write_text("prior export")
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.run_benchmark",
            "--deadline-ms",
            "1",
            "--output",
            str(tmp_path),
        ],
        capture_output=True,
        check=False,
    )
    assert process.returncode == 2
    assert path.read_text() == "prior export"
    assert list(tmp_path.iterdir()) == [path]

from dataclasses import asdict

import pytest

from src.benchmark import runner
from src.benchmark.runner import run_benchmark
from src.benchmark.statistics import summarize
from src.models import ExperimentConfig, FailureReason, Operation, Scenario
from src.reporting.exporter import BENCHMARK_COLUMNS, csv_text, json_text, write_text
from src.rsa.keygen import GenerationLimit


def test_benchmark_counts_and_seed():
    config = ExperimentConfig(trials=2, include_reference=False, audit_budget_ms=5000)
    first = run_benchmark(config)
    second = run_benchmark(config)
    assert len(first) == len(second) == 108
    assert all(row.success for row in first)
    assert [row.prime_distance for row in first] == [row.prime_distance for row in second]
    assert len(summarize(first)) == 54
    assert all(row.count == 2 and row.p95_ns == row.max_ns for row in summarize(first))


def test_benchmark_reference_runs_with_oaep():
    rows = run_benchmark(ExperimentConfig(trials=1, audit_budget_ms=5000))
    assert len(rows) == 56
    reference = [row for row in rows if row.scenario is Scenario.SECURE_REFERENCE]
    assert len(reference) == 2
    assert all(row.success and row.prime_distance is None for row in reference)
    assert {row.operation for row in reference} == {Operation.KEY_GENERATION, Operation.ROUND_TRIP}


@pytest.mark.parametrize(
    "config",
    [ExperimentConfig(trials=0), ExperimentConfig(audit_budget_ms=0), ExperimentConfig(seed=-1)],
)
def test_invalid_config(config):
    with pytest.raises(ValueError):
        run_benchmark(config)


def test_generation_failure_has_no_invented_followup_rows(monkeypatch):
    def fail(*_args, **_kwargs):
        raise GenerationLimit

    monkeypatch.setattr(runner, "generate_toy", fail)
    rows = run_benchmark(ExperimentConfig(trials=1, include_reference=False))
    assert len(rows) == 18
    assert all(row.failure_reason is FailureReason.GENERATION_LIMIT for row in rows)
    assert not any(row.success for row in rows)


def test_elapsed_budget_and_export(monkeypatch, tmp_path):
    ticks = iter(range(0, 1_000_000_000, 2_000_000))
    monkeypatch.setattr(runner, "perf_counter_ns", lambda: next(ticks))
    rows = run_benchmark(ExperimentConfig(trials=1, include_reference=False, audit_budget_ms=1))
    assert all(row.timeout and row.failure_reason is FailureReason.TIME_BUDGET for row in rows)
    assert all(not row.success for row in rows)
    assert all(row.stdev_ns == 0 and row.timeouts == 1 for row in summarize(rows))
    records = [asdict(row) for row in rows]
    path = tmp_path / "exports" / "lab.csv"
    write_text(path, csv_text(records, BENCHMARK_COLUMNS))
    assert path.read_text(encoding="utf-8").splitlines()[0] == ",".join(BENCHMARK_COLUMNS)
    write_text(path, json_text(records))
    assert "TIME_BUDGET" in path.read_text(encoding="utf-8")
    assert not list(path.parent.glob("tmp*"))

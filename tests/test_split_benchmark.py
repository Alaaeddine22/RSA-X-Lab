from collections import Counter, defaultdict
from itertools import count

from src.benchmark import runner
from src.benchmark.runner import run_benchmark
from src.benchmark.statistics import summarize
from src.models import ExperimentConfig, FailureReason, Operation, Scenario


def test_split_mode_covers_toy_and_oaep_and_keeps_round_trip():
    rows = run_benchmark(ExperimentConfig(trials=1, audit_budget_ms=5000), split_crypto=True)
    counts = Counter(row.operation for row in rows)
    assert counts == {
        Operation.KEY_GENERATION: 19,
        Operation.LOCAL_AUDIT: 18,
        Operation.ENCRYPTION: 19,
        Operation.DECRYPTION: 19,
        Operation.ROUND_TRIP: 19,
    }
    assert len(summarize(rows)) == 94 and all(row.success for row in rows)
    assert all(
        row.prime_distance is None for row in rows if row.scenario is Scenario.SECURE_REFERENCE
    )


def test_split_timestamps_have_individual_budgets(monkeypatch):
    ticks = count(step=1_000_000)
    monkeypatch.setattr(runner, "perf_counter_ns", lambda: next(ticks))
    rows = run_benchmark(
        ExperimentConfig(trials=1, include_reference=False, audit_budget_ms=1),
        split_crypto=True,
    )
    groups = defaultdict(dict)
    for row in rows:
        groups[row.experiment_id][row.operation] = row

    for operations in groups.values():
        encryption = operations[Operation.ENCRYPTION]
        decryption = operations[Operation.DECRYPTION]
        total = operations[Operation.ROUND_TRIP]
        assert encryption.elapsed_ns == decryption.elapsed_ns == 1_000_000
        assert total.elapsed_ns == 2_000_000 and total.timeout
        assert total.failure_reason is FailureReason.TIME_BUDGET
        assert encryption.success and decryption.success

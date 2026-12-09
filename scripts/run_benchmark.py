"""Génère les mesures CSV, JSON et leurs métadonnées."""

import argparse
import json
import os
import platform
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from src.benchmark.runner import run_benchmark
from src.benchmark.statistics import Summary, summarize
from src.config import MAX_GENERATION_ATTEMPTS, RESULTS, TOY_BITS
from src.execution import ExecutionStatus, run_process
from src.models import ExperimentConfig
from src.reporting.exporter import BENCHMARK_COLUMNS, csv_text, json_text, write_text

RESULT_FILES = ("benchmark.csv", "benchmark.json", "summary.csv", "metadata.json")


def _supervised_export(args: argparse.Namespace) -> None:
    with TemporaryDirectory(prefix="rsa-x-benchmark-") as work:
        staging = Path(work)
        command = (
            sys.executable,
            "-X",
            "utf8",
            "-m",
            "scripts.run_benchmark",
            "--trials",
            str(args.trials),
            "--seed",
            str(args.seed),
            "--budget-ms",
            str(args.budget_ms),
            "--output",
            work,
        )
        if args.sans_reference:
            command += ("--sans-reference",)
        result = run_process(command, deadline_ms=args.deadline_ms)
        if result.status is not ExecutionStatus.COMPLETED:
            raise ValueError(result.error)
        exports = {name: (staging / name).read_text(encoding="utf-8") for name in RESULT_FILES}
        metadata = json.loads(exports["metadata.json"])
        metadata.update(batch_deadline_ms=args.deadline_ms, batch_wall_ns=result.wall_ns)
        exports["metadata.json"] = json_text(metadata)
        for name, content in exports.items():
            write_text(args.output / name, content)
        print(result.output.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--seed", type=int, default=314159)
    parser.add_argument("--budget-ms", type=int, default=250)
    parser.add_argument("--sans-reference", action="store_true")
    parser.add_argument(
        "--deadline-ms", type=int, help="Délai d’arrêt du processus pour le lot complet."
    )
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    config = ExperimentConfig(args.trials, args.seed, not args.sans_reference, args.budget_ms)
    try:
        if args.deadline_ms is not None:
            _supervised_export(args)
            return
        rows = run_benchmark(config, split_crypto=True)
    except ValueError as error:
        parser.error(str(error))
    records = [asdict(row) for row in rows]
    stats = [asdict(row) for row in summarize(rows)]
    metadata = {
        "utc": datetime.now(UTC).isoformat(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "python": platform.python_version(),
        "packages": {
            name: version(name)
            for name in ("cryptography", "pandas", "plotly", "streamlit", "sympy")
        },
        "config": asdict(config),
        "toy_bits": TOY_BITS,
        "generation_attempt_limit": MAX_GENERATION_ATTEMPTS,
        "observations": len(rows),
        "operations_observed": sorted({row.operation.value for row in rows}),
        "crypto_timing": "split_and_round_trip",
        "budget_semantics": "checked_after_completion",
        "cryptanalysis_runs": 0,
    }
    write_text(args.output / "benchmark.csv", csv_text(records, BENCHMARK_COLUMNS))
    write_text(args.output / "benchmark.json", json_text(records))
    write_text(args.output / "summary.csv", csv_text(stats, tuple(Summary.__dataclass_fields__)))
    write_text(args.output / "metadata.json", json_text(metadata))
    print(
        f"{len(rows)} mesures ; {len(stats)} groupes ; {sum(r.timeout for r in rows)} dépassements."
    )


if __name__ == "__main__":
    main()

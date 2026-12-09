"""Publie les observations du catalogue dans des fichiers distincts."""

import argparse
import platform
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from src.benchmark.demonstrations import DemoObservation, collect_demonstrations
from src.config import RESULTS
from src.lessons import DEFAULT_DEADLINE_MS, DEFAULT_STEPS
from src.reporting.exporter import csv_text, json_text, write_text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--deadline-ms", type=int, default=DEFAULT_DEADLINE_MS)
    parser.add_argument("--iteration-limit", type=int, default=DEFAULT_STEPS)
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    try:
        rows = collect_demonstrations(
            args.trials, deadline_ms=args.deadline_ms, iteration_limit=args.iteration_limit
        )
    except ValueError as error:
        parser.error(str(error))
    records = [asdict(row) for row in rows]
    write_text(
        args.output / "demonstrations.csv",
        csv_text(records, tuple(DemoObservation.__dataclass_fields__)),
    )
    write_text(args.output / "demonstrations.json", json_text(records))
    metadata = {
        "utc": datetime.now(UTC).isoformat(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "python": platform.python_version(),
        "clock": "time.perf_counter_ns",
        "trials_per_example": args.trials,
        "deadline_ms": args.deadline_ms,
        "iteration_limit": args.iteration_limit,
        "observations": len(rows),
        "completed_and_valid": sum(row.success for row in rows),
    }
    write_text(args.output / "demonstrations_metadata.json", json_text(metadata))
    print(f"{len(rows)} observations arithmétiques, {sum(row.success for row in rows)} validées.")


if __name__ == "__main__":
    main()

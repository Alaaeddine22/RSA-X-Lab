"""Sérialisation publique des mesures et écriture atomique par fichier."""

import csv
import json
from collections.abc import Iterable, Mapping
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from src.models import BenchmarkResult

BENCHMARK_COLUMNS = tuple(BenchmarkResult.__dataclass_fields__)


def csv_text(records: Iterable[Mapping[str, Any]], columns: tuple[str, ...]) -> str:
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue()


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        dir=path.parent, encoding="utf-8", mode="w", newline="\n", delete=False
    ) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(text)
        except OSError:
            handle.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)

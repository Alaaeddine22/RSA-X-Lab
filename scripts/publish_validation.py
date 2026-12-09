"""Génère les indicateurs du tableau de bord à partir des preuves de recette."""

import argparse
import json
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

from src.config import RESULTS, ROOT
from src.reporting.exporter import json_text, write_text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junit", required=True, type=Path)
    parser.add_argument("--coverage", required=True, type=Path)
    args = parser.parse_args()
    suite = ElementTree.parse(args.junit).getroot()
    cases = list(suite.iter("testcase"))
    statuses = re.findall(
        r"^\|\s*(REC-\d{2})\s*\|[^|]+\|\s*(PASS|FAIL|BLOCKED)\s*\|",
        (ROOT / "docs/ACCEPTANCE_REPORT.md").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    expected = {f"REC-{index:02}" for index in range(1, 19)}
    if not cases or len(statuses) != len(expected) or {code for code, _ in statuses} != expected:
        parser.error("Recette incomplète. Le rapport doit contenir les 18 critères et les tests.")
    failures = sum(
        case.find("failure") is not None or case.find("error") is not None for case in cases
    )
    skipped = sum(case.find("skipped") is not None for case in cases)
    coverage = json.loads(args.coverage.read_text(encoding="utf-8"))
    record = {
        "utc": datetime.now(UTC).isoformat(),
        "source": "pytest JUnit XML, coverage JSON et docs/ACCEPTANCE_REPORT.md",
        "tests": len(cases) - skipped,
        "passed": len(cases) - skipped - failures,
        "failures": failures,
        "skipped": skipped,
        "coverage_percent": round(coverage["totals"]["percent_covered"], 2),
        "acceptance": dict(Counter(status for _, status in statuses)),
    }
    write_text(RESULTS / "validation.json", json_text(record))
    print(json_text(record))


if __name__ == "__main__":
    main()

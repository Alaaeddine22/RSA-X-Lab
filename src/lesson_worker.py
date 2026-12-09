"""Point d’entrée du processus enfant pour les exemples du cours."""

import argparse
import json
from dataclasses import asdict

from src.lessons import Lesson, trace_lesson


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Lesson, choices=tuple(Lesson))
    parser.add_argument("iteration_limit", type=int)
    args = parser.parse_args()
    print(json.dumps(asdict(trace_lesson(args.lesson, iteration_limit=args.iteration_limit))))


if __name__ == "__main__":
    main()

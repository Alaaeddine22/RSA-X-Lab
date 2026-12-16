"""Reproducible timing collection on tiny, internally generated keys only."""

from random import Random

from src.classroom_factorization import Method, factor_classroom
from src.config import RESULTS
from src.models import Scenario
from src.reporting.exporter import csv_text, json_text, write_text
from src.rsa.keygen import generate_toy

SEED = 445109
TRIALS = 6
FIELDS = (
    "bits",
    "scenario",
    "method",
    "trial",
    "elapsed_ns",
    "iterations",
    "success",
    "status",
    "expected_factor",
    "validation_correct",
    "prime_distance",
)


def collect():
    rng = Random(SEED)
    rows = []
    for bits in (16, 24):
        for trial in range(1, TRIALS + 1):
            for scenario in (Scenario.CLOSE_PRIMES, Scenario.FAR_PRIMES):
                [key] = generate_toy(scenario, bits, choose=rng.randrange)
                distance = abs(key.private.p - key.private.q)
                for method in (Method.TRIAL, Method.FERMAT):
                    observed = factor_classroom(method, key.public.modulus)
                    rows.append(
                        dict(
                            zip(
                                FIELDS,
                                (
                                    bits,
                                    scenario.value,
                                    method.value,
                                    trial,
                                    observed.elapsed_ns,
                                    observed.steps,
                                    observed.factors is not None,
                                    observed.status.value,
                                    True,
                                    bool(observed.factors)
                                    and set(observed.factors) == {key.private.p, key.private.q},
                                    distance,
                                ),
                                strict=True,
                            )
                        )
                    )
            first, second = generate_toy(Scenario.SHARED_PRIME, bits, choose=rng.randrange)
            [unrelated] = generate_toy(Scenario.SMALL_MODULUS, bits, choose=rng.randrange)
            while {first.private.p, first.private.q} & {unrelated.private.p, unrelated.private.q}:
                [unrelated] = generate_toy(Scenario.SMALL_MODULUS, bits, choose=rng.randrange)
            for scenario, peer, expected in (
                ("SHARED_PRIME", second, True),
                ("COPRIME_CONTROL", unrelated, False),
            ):
                observed = factor_classroom(
                    Method.GCD, first.public.modulus, peer=peer.public.modulus
                )
                correct = (
                    (
                        bool(observed.factors)
                        and set(observed.factors) == {first.private.p, first.private.q}
                    )
                    if expected
                    else observed.factors is None
                )
                rows.append(
                    dict(
                        zip(
                            FIELDS,
                            (
                                bits,
                                scenario,
                                Method.GCD.value,
                                trial,
                                observed.elapsed_ns,
                                observed.steps,
                                observed.factors is not None,
                                observed.status.value,
                                expected,
                                correct,
                                None,
                            ),
                            strict=True,
                        )
                    )
                )
    return rows


def main():
    records = collect()
    folder = RESULTS / "classroom_search"
    write_text(folder / "benchmark.csv", csv_text(records, FIELDS))
    write_text(folder / "benchmark.json", json_text(records))
    write_text(
        folder / "metadata.json",
        json_text(
            {
                "seed": SEED,
                "trials_per_cell": TRIALS,
                "observations": len(records),
                "bits": [16, 24],
                "timing": "perf_counter_ns, calcul et validation des facteurs, sans processus",
                "scope": "clés synthétiques générées localement",
            }
        ),
    )
    print(
        f"{sum(row['validation_correct'] for row in records)}/{len(records)} résultats attendus vérifiés."
    )


if __name__ == "__main__":
    main()

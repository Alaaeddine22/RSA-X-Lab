"""Interprétation des comptages par rapport à une référence connue."""

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from math import gcd, prod

from src.quantum.models import MIN_SHOTS, PHASE_QUBITS, REFERENCES, Example

MIN_PEAK_MASS = 0.65
MAX_TRIAL_PERIOD = 8


@dataclass(frozen=True, slots=True)
class PeriodEstimate:
    period: int
    hits: int
    shots: int

    @property
    def mass(self) -> float:
        return self.hits / self.shots


class EstimationStatus(StrEnum):
    UNIQUE = "unique"
    INSUFFICIENT = "mesures insuffisantes"
    AMBIGUOUS = "histogramme ambigu"
    NO_MATCH = "grille incompatible"
    INVALID = "mesures invalides"


@dataclass(frozen=True, slots=True)
class PeriodAnalysis:
    status: EstimationStatus
    candidates: tuple[PeriodEstimate, ...] = ()

    @property
    def estimate(self) -> PeriodEstimate | None:
        return self.candidates[0] if self.status is EstimationStatus.UNIQUE else None

    def matches_encoded(self, example: Example) -> bool | None:
        estimate = self.estimate
        return estimate.period == REFERENCES[example].period if estimate else None


def reference_factors_match(example: Example) -> bool:
    reference = REFERENCES[example]
    return prod(reference.factors) == reference.modulus


def _period_buckets(period: int) -> frozenset[str]:
    return frozenset(
        format(round(Fraction(k << PHASE_QUBITS, period)), f"0{PHASE_QUBITS}b")
        for k in range(period)
    )


def phase_buckets(example: Example) -> frozenset[str]:
    return _period_buckets(REFERENCES[example].period)


def analyze_cycle_period(counts: dict[str, int]) -> PeriodAnalysis:
    """Cherche une grille unique dans les histogrammes des cycles de cours."""
    if any(
        len(bits) != PHASE_QUBITS or set(bits) - {"0", "1"} or type(count) is not int or count <= 0
        for bits, count in counts.items()
    ):
        return PeriodAnalysis(EstimationStatus.INVALID)
    total = sum(counts.values())
    if total < MIN_SHOTS or len(counts) < 2:
        return PeriodAnalysis(EstimationStatus.INSUFFICIENT)
    candidates = []
    for period in range(2, MAX_TRIAL_PERIOD + 1):
        observed = [counts.get(bucket, 0) for bucket in _period_buckets(period)]
        hits = sum(observed)
        if hits / total >= MIN_PEAK_MASS and min(observed) * 2 * period >= total:
            candidates.append(PeriodEstimate(period, hits, total))
    if not candidates:
        return PeriodAnalysis(EstimationStatus.NO_MATCH)
    status = EstimationStatus.UNIQUE if len(candidates) == 1 else EstimationStatus.AMBIGUOUS
    return PeriodAnalysis(status, tuple(candidates))


def estimate_cycle_period(counts: dict[str, int]) -> PeriodEstimate | None:
    return analyze_cycle_period(counts).estimate


def reference_congruence(example: Example) -> tuple[int, int]:
    """Évalue la congruence sur la période publiée, indépendamment de l’estimation."""
    reference = REFERENCES[example]
    x = 2 ** (reference.period // 2)
    return x, (x * x - 1) % reference.modulus


def peak_mass(example: Example, counts: dict[str, int]) -> float | None:
    total = sum(counts.values())
    if total == 0:
        return None
    return sum(counts.get(bucket, 0) for bucket in phase_buckets(example)) / total


def statevector_bytes(example: Example) -> int:
    """Taille brute d’un vecteur dense complex128, hors surcoûts."""
    return 16 << REFERENCES[example].qubits


def modular_factors(example: Example, counts: dict[str, int]) -> tuple[int, int] | None:
    """Recover factors only for the two public classroom examples from measured phase peaks."""
    if not isinstance(example, Example):
        raise ValueError("Exemple de cours non autorisé.")
    estimate = analyze_cycle_period(counts).estimate
    modulus = int(example)
    if estimate is None or estimate.period % 2 or pow(2, estimate.period, modulus) != 1:
        return None
    x = pow(2, estimate.period // 2, modulus)
    p, q = sorted((gcd(x - 1, modulus), gcd(x + 1, modulus)))
    return (p, q) if 1 < p < q < modulus and p * q == modulus else None

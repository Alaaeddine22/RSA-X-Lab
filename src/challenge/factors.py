"""Grade a student's proposed decomposition; never search for factors."""

from dataclasses import dataclass

from src.arithmetic import check_factor_witness
from src.classroom_factorization import MAX_BITS


@dataclass(frozen=True, slots=True)
class FactorGrade:
    product_correct: bool
    prime_factors: bool
    distinct: bool

    @property
    def correct(self) -> bool:
        return self.product_correct and self.prime_factors and self.distinct


def grade_factors(n: int, left: str, right: str) -> FactorGrade:
    if type(n) is not int or n.bit_length() not in (16, MAX_BITS):
        raise ValueError("Choisissez un module de cours de 16 ou 24 bits.")
    if any(
        not value.isascii() or not value.isdecimal() or len(value) > 8 for value in (left, right)
    ):
        raise ValueError("Saisissez deux entiers décimaux positifs.")
    p, q = int(left), int(right)
    if not (2 <= p < n and 2 <= q < n):
        raise ValueError("Les deux propositions doivent être comprises entre 2 et n − 1.")
    checks = check_factor_witness(n, p, q)
    return FactorGrade(
        bool(checks.decomposition_valid), bool(checks.prime_factors_confirmed), p != q
    )

"""Calculs de cours bornés, à partir d’opérandes et de candidats fournis."""

from dataclasses import dataclass, replace
from math import gcd

from sympy import isprime

from src.execution import ExecutionStatus
from src.models import RSAKeyPair

MAX_OPERAND = 4095
MAX_CANDIDATES = 8
MAX_EUCLID_STEPS = 20


@dataclass(frozen=True, slots=True)
class ArithmeticChecks:
    calculation_correct: bool | None = None
    confirmed_divisors: tuple[int, ...] | None = None
    decomposition_valid: bool | None = None
    prime_factors_confirmed: bool | None = None
    gcd_value: int | None = None
    common_factor_absent: bool | None = None


def check_factor_witness(modulus: int, left: int, right: int) -> ArithmeticChecks:
    """Contrôle uniquement les deux facteurs proposés ou déjà connus."""
    if any(type(value) is not int for value in (modulus, left, right)):
        raise ValueError("Les paramètres de la décomposition doivent être entiers.")
    return ArithmeticChecks(
        decomposition_valid=modulus > 1 and min(left, right) > 1 and left * right == modulus,
        prime_factors_confirmed=bool(isprime(left) and isprime(right)),
    )


@dataclass(frozen=True, slots=True)
class ArithmeticResult:
    steps: tuple[str, ...]
    summary: str
    confirmed: bool
    operand_bits: int
    status: ExecutionStatus = ExecutionStatus.COMPLETED
    checks: ArithmeticChecks | None = None


def _check_operand(value: int, minimum: int = 0) -> None:
    if type(value) is not int or not minimum <= value <= MAX_OPERAND:
        raise ValueError(f"Saisissez un entier entre {minimum} et {MAX_OPERAND}.")


def parse_candidates(raw: str) -> tuple[int, ...]:
    parts = [part.strip() for part in raw.split(",")]
    if not 1 <= len(parts) <= MAX_CANDIDATES or any(
        not part.isascii() or not part.isdecimal() or len(part) > 4 for part in parts
    ):
        raise ValueError(f"Saisissez entre 1 et {MAX_CANDIDATES} entiers séparés par des virgules.")
    return tuple(int(part) for part in parts)


def verify_divisors(dividend: int, candidates: tuple[int, ...]) -> ArithmeticResult:
    _check_operand(dividend, 1)
    if not 1 <= len(candidates) <= MAX_CANDIDATES:
        raise ValueError(f"Fournissez entre 1 et {MAX_CANDIDATES} candidats.")
    steps = []
    divisors = []
    correct = True
    for candidate in candidates:
        _check_operand(candidate, 1)
        quotient, remainder = divmod(dividend, candidate)
        correct &= dividend == candidate * quotient + remainder and 0 <= remainder < candidate
        if remainder == 0:
            divisors.append(candidate)
        steps.append(
            f"{dividend} = {candidate} × {quotient} + {remainder} "
            f"(quotient {quotient}, reste {remainder})"
        )
    return ArithmeticResult(
        tuple(steps),
        f"{len(divisors)} candidat(s) sur {len(candidates)} divisent {dividend}.",
        len(divisors) == len(candidates),
        max(dividend, *candidates).bit_length(),
        checks=ArithmeticChecks(calculation_correct=correct, confirmed_divisors=tuple(divisors)),
    )


def fermat_identity(left: int, right: int, *, modulus: int | None = None) -> ArithmeticResult:
    _check_operand(left, 3)
    _check_operand(right, 3)
    if left % 2 == 0 or right % 2 == 0:
        raise ValueError("Saisissez deux facteurs impairs connus.")
    if modulus is not None:
        _check_operand(modulus, 2)
    return _factor_identity(left, right, modulus=modulus)


def generated_key_identity(key: RSAKeyPair) -> ArithmeticResult:
    """Vérifie l’identité à partir des facteurs déjà détenus dans la session."""
    p, q = key.private.p, key.private.q
    result = _factor_identity(p, q, modulus=key.public.modulus)
    return replace(
        result,
        confirmed=result.confirmed and p * q == key.public.modulus,
        operand_bits=key.public.modulus.bit_length(),
    )


def _factor_identity(left: int, right: int, *, modulus: int | None) -> ArithmeticResult:
    mean, half_distance = (left + right) // 2, abs(right - left) // 2
    product = left * right
    difference = mean**2 - half_distance**2
    target = product if modulus is None else modulus
    checks = check_factor_witness(target, left, right)
    return ArithmeticResult(
        (
            f"a = ({left} + {right}) / 2 = {mean}",
            f"b = |{right} − {left}| / 2 = {half_distance}",
            f"{left} × {right} = {product} et {mean}² − {half_distance}² = {difference}",
        ),
        f"Distance entre les facteurs : {abs(right - left)}. Identité vérifiée : {product} = {difference}.",
        product == difference,
        target.bit_length(),
        checks=replace(checks, calculation_correct=product == difference),
    )


def euclid_trace(left: int, right: int) -> ArithmeticResult:
    _check_operand(left)
    _check_operand(right)
    if left == right == 0:
        raise ValueError("Au moins un des deux entiers doit être positif.")
    a, b = max(left, right), min(left, right)
    steps = []
    while b:
        if len(steps) >= MAX_EUCLID_STEPS:
            return ArithmeticResult(
                tuple(steps),
                "Le plafond de divisions euclidiennes a été atteint.",
                False,
                max(left, right).bit_length(),
                ExecutionStatus.ITERATION_LIMIT,
            )
        quotient, remainder = divmod(a, b)
        steps.append(
            f"{a} = {b} × {quotient} + {remainder} (quotient {quotient}, reste {remainder})"
        )
        a, b = b, remainder
    correct = a == gcd(left, right)
    return ArithmeticResult(
        tuple(steps),
        f"PGCD({left}, {right}) = {a}",
        correct,
        max(left, right).bit_length(),
        checks=ArithmeticChecks(
            calculation_correct=correct,
            gcd_value=a,
            common_factor_absent=a == 1,
        ),
    )

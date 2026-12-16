"""Bounded factorization of tiny synthetic classroom moduli, not production RSA."""

from dataclasses import dataclass
from enum import StrEnum
from math import isqrt
from time import perf_counter_ns

from sympy import isprime

from src.execution import ExecutionStatus

MAX_BITS = 24
MAX_STEPS = 8192


class Method(StrEnum):
    TRIAL = "Division d’essai · recherche"
    FERMAT = "Fermat · recherche"
    GCD = "PGCD · lot pédagogique"


@dataclass(frozen=True, slots=True)
class FactorResult:
    status: ExecutionStatus
    steps: int
    elapsed_ns: int
    factors: tuple[int, int] | None = None


def _valid_modulus(n: int) -> bool:
    return type(n) is int and 3 <= n < (1 << MAX_BITS) and n % 2 == 1


def factor_classroom(
    method: Method, n: int, *, peer: int | None = None, limit: int = MAX_STEPS
) -> FactorResult:
    """Only tiny odd classroom integers; no key imports, ciphertext or network inputs."""
    if not isinstance(method, Method) or not _valid_modulus(n):
        raise ValueError("Module impair pédagogique de 24 bits au maximum.")
    if type(limit) is not int or not 1 <= limit <= MAX_STEPS:
        raise ValueError("Plafond de calcul invalide.")
    if method is Method.GCD and (not _valid_modulus(peer) or n == peer):
        raise ValueError("Deux modules pédagogiques distincts sont nécessaires.")
    start = perf_counter_ns()

    def result(steps, factors=None, status=ExecutionStatus.COMPLETED):
        valid = None
        if factors is not None:
            p, q = sorted(factors)
            if p != q and p * q == n and isprime(p) and isprime(q):
                valid = (p, q)
        return FactorResult(status, steps, perf_counter_ns() - start, valid)

    if method is Method.TRIAL:
        for step, candidate in enumerate(range(3, isqrt(n) + 1, 2), 1):
            if step > limit:
                return result(limit, status=ExecutionStatus.ITERATION_LIMIT)
            if n % candidate == 0:
                return result(step, (candidate, n // candidate))
        return result((isqrt(n) - 1) // 2)
    if method is Method.FERMAT:
        a = isqrt(n)
        if a * a < n:
            a += 1
        for step in range(1, limit + 1):
            difference = a * a - n
            b = isqrt(difference)
            if b * b == difference:
                return result(step, (a - b, a + b))
            a += 1
        return result(limit, status=ExecutionStatus.ITERATION_LIMIT)
    a, b = n, peer
    steps = 0
    while b:
        if steps == limit:
            return result(steps, status=ExecutionStatus.ITERATION_LIMIT)
        a, b = b, a % b
        steps += 1
    return result(steps, (a, n // a) if 1 < a < n else None)

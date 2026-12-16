"""Independent supervised search and verification on locally generated toy keys."""

import json
import sys
from dataclasses import dataclass

from src.classroom_factorization import MAX_BITS, MAX_STEPS, FactorResult, Method
from src.execution import ExecutionStatus, run_process
from src.models import RSAPublicKey


@dataclass(frozen=True, slots=True)
class ClassroomExperiment:
    result: FactorResult
    wall_ns: int


def run_classroom(
    method: Method,
    public: RSAPublicKey,
    *,
    peer: RSAPublicKey | None = None,
    limit: int = MAX_STEPS,
    deadline_ms: int = 5000,
) -> ClassroomExperiment:
    if public.modulus.bit_length() not in (16, MAX_BITS):
        raise ValueError("Sélectionnez une clé synthétique de 16 ou 24 bits.")
    if peer is not None and peer.modulus.bit_length() not in (16, MAX_BITS):
        raise ValueError("Le second module doit également être pédagogique.")
    response = run_process(
        (
            sys.executable,
            "-m",
            "src.classroom_factor_worker",
            method.value,
            str(public.modulus),
            str(peer.modulus) if peer else "",
            str(limit),
        ),
        deadline_ms=deadline_ms,
    )
    if response.status is not ExecutionStatus.COMPLETED:
        return ClassroomExperiment(FactorResult(response.status, 0, 0), response.wall_ns)
    try:
        data = json.loads(response.output)
        factors = tuple(data["factors"]) if data["factors"] is not None else None
        result = FactorResult(
            ExecutionStatus(data["status"]), data["steps"], data["elapsed_ns"], factors
        )
        if factors and (len(factors) != 2 or factors[0] * factors[1] != public.modulus):
            raise ValueError("Décomposition invalide.")
    except (ValueError, TypeError, KeyError):
        result = FactorResult(ExecutionStatus.ERROR, 0, 0)
    return ClassroomExperiment(result, response.wall_ns)


def validate_classroom_parameters(public: RSAPublicKey, factors: tuple[int, int]) -> dict:
    """Check a pair obtained in the bounded classroom experiment, with a known test message."""
    from math import gcd

    from sympy import isprime

    if public.modulus.bit_length() not in (16, 24):
        raise ValueError("La validation est limitée aux clés de cours de 16 et 24 bits.")
    p, q = factors
    if p == q or p * q != public.modulus or not isprime(p) or not isprime(q):
        raise ValueError("Décomposition pédagogique non valide.")
    phi = (p - 1) * (q - 1)
    if not 1 < public.exponent < phi or gcd(public.exponent, phi) != 1:
        raise ValueError("Exposant public incompatible.")
    d = pow(public.exponent, -1, phi)
    # Independent test vector: neither a saved private key nor its plaintext is loaded.
    witness = 42
    cipher = pow(witness, public.exponent, public.modulus)
    decoded = pow(cipher, d, public.modulus)
    return {
        "valid": decoded == witness,
        "p": p,
        "q": q,
        "phi": phi,
        "d": d,
        "witness": witness,
        "cipher": cipher,
        "decoded": decoded,
    }

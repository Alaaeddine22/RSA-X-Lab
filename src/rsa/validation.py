"""Contrôles appliqués aux données privées détenues par le générateur."""

from math import gcd

from sympy import isprime

from src.config import CLOSE_DISTANCE, REFERENCE_BITS, TOY_BITS
from src.models import AuditResult, RSAKeyPair


def validate_pair(key: RSAKeyPair) -> bool:
    n, e = key.public.modulus, key.public.exponent
    p, q, d = key.private.p, key.private.q, key.private.exponent
    if any(type(value) is not int for value in (n, e, p, q, d)):
        return False
    if not (n > 0 and n.bit_length() in TOY_BITS and 2 < min(p, q) < n and max(p, q) < n):
        return False
    if p == q or p * q != n or not (isprime(p) and isprime(q)):
        return False
    totient = (p - 1) * (q - 1)
    return 1 < e < totient and 0 < d < totient and gcd(e, totient) == 1 and (e * d) % totient == 1


def audit_generated(keys: tuple[RSAKeyPair, ...]) -> tuple[AuditResult, ...]:
    """Retourne les anomalies de génération sans exporter les facteurs."""
    if not 1 <= len(keys) <= 2:
        raise ValueError("Le contrôle accepte un lot généré de une ou deux clés.")
    seen: dict[int, set[int]] = {}
    for key in keys:
        for prime in (key.private.p, key.private.q):
            seen.setdefault(prime, set()).add(key.public.modulus)
    return tuple(
        AuditResult(
            valid=validate_pair(key),
            modulus_bits=key.public.modulus.bit_length(),
            undersized=key.public.modulus.bit_length() < REFERENCE_BITS,
            close_primes=abs(key.private.p - key.private.q) <= CLOSE_DISTANCE,
            repeated_prime=any(len(seen[prime]) > 1 for prime in (key.private.p, key.private.q)),
        )
        for key in keys
    )

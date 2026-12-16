"""Contrôles appliqués aux données privées détenues par le générateur."""

from dataclasses import dataclass
from math import gcd

from src.arithmetic import check_factor_witness
from src.config import CLOSE_DISTANCE, REFERENCE_BITS, TOY_BITS
from src.models import AuditResult, RSAKeyPair


@dataclass(frozen=True, slots=True)
class PairChecks:
    domain_valid: bool
    decomposition_valid: bool | None = None
    prime_factors_confirmed: bool | None = None
    factors_distinct: bool | None = None
    totient: int | None = None
    inverse_valid: bool | None = None

    @property
    def valid(self) -> bool:
        return self.inverse_valid is True


def check_pair(key: RSAKeyPair) -> PairChecks:
    """Vérifie les paramètres détenus sans calculer d’exposant privé."""
    n, e = key.public.modulus, key.public.exponent
    p, q, d = key.private.p, key.private.q, key.private.exponent
    if any(type(value) is not int for value in (n, e, p, q, d)):
        return PairChecks(False)
    if not (n > 0 and n.bit_length() in TOY_BITS and 2 < min(p, q) < n and max(p, q) < n):
        return PairChecks(False)
    witness = check_factor_witness(n, p, q)
    distinct = p != q
    if not (distinct and witness.decomposition_valid and witness.prime_factors_confirmed):
        return PairChecks(
            True, witness.decomposition_valid, witness.prime_factors_confirmed, distinct
        )
    totient = (p - 1) * (q - 1)
    inverse_valid = (
        1 < e < totient and 0 < d < totient and gcd(e, totient) == 1 and (e * d) % totient == 1
    )
    return PairChecks(True, True, True, True, totient, inverse_valid)


def validate_pair(key: RSAKeyPair) -> bool:
    return check_pair(key).valid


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

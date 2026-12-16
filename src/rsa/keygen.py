"""Construction de clés fictives ou d'une référence OAEP éphémère."""

from collections.abc import Callable
from math import gcd
from secrets import randbelow

from cryptography.hazmat.primitives.asymmetric import rsa
from sympy import nextprime

from src.config import (
    CLOSE_DISTANCE,
    MAX_GENERATION_ATTEMPTS,
    PUBLIC_EXPONENT,
    REFERENCE_BITS,
    TOY_BITS,
)
from src.models import RSAKeyPair, RSAPrivateKey, RSAPublicKey, Scenario


class GenerationLimit(RuntimeError):
    """Le budget de tentatives du générateur a été épuisé."""


def _prime(bits: int, choose: Callable[[int], int]) -> int:
    lower = 1 << (bits - 1)
    prime = int(nextprime(lower + choose(lower)))
    return prime if prime < 2 * lower else int(nextprime(lower))


def _pair(p: int, q: int) -> RSAKeyPair:
    totient = (p - 1) * (q - 1)
    exponent = next(
        (e for e in (PUBLIC_EXPONENT, 257) if e < totient and gcd(e, totient) == 1), None
    )
    if exponent is None:
        exponent = next(e for e in range(3, 131, 2) if gcd(e, totient) == 1)
    return RSAKeyPair(
        RSAPublicKey(p * q, exponent), RSAPrivateKey(p, q, pow(exponent, -1, totient))
    )


def generate_toy(
    scenario: Scenario,
    bits: int,
    *,
    choose: Callable[[int], int] = randbelow,
) -> tuple[RSAKeyPair, ...]:
    """Génère une clé ou une paire de clés pour le scénario de réutilisation."""
    if not isinstance(scenario, Scenario) or scenario is Scenario.SECURE_REFERENCE:
        raise ValueError("Sélectionnez un scénario pédagogique.")
    if type(bits) is not int or bits not in TOY_BITS:
        raise ValueError("Taille de module pédagogique invalide.")
    for _ in range(MAX_GENERATION_ATTEMPTS):
        p = _prime(bits // 2, choose)
        if scenario is Scenario.CLOSE_PRIMES:
            q = int(nextprime(p + 2 * choose(4)))
            if q - p > CLOSE_DISTANCE:
                continue
        else:
            q = _prime(bits // 2, choose)
        if scenario is Scenario.FAR_PRIMES and abs(p - q) <= CLOSE_DISTANCE:
            continue
        candidates = (q,)
        if scenario is Scenario.SHARED_PRIME:
            candidates += (_prime(bits // 2, choose),)
        if len(set((p, *candidates))) != 1 + len(candidates):
            continue
        if all(
            partner.bit_length() == bits // 2 and (p * partner).bit_length() == bits
            for partner in candidates
        ):
            return tuple(_pair(p, partner) for partner in candidates)
    raise GenerationLimit("Le générateur a atteint sa limite de tentatives.")


def generate_reference() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=PUBLIC_EXPONENT, key_size=REFERENCE_BITS)


def reference_public(key: rsa.RSAPrivateKey) -> RSAPublicKey:
    numbers = key.public_key().public_numbers()
    return RSAPublicKey(numbers.n, numbers.e)

"""Blind, internally generated 16-bit exercise; grading checks submitted values only."""

from dataclasses import dataclass
from math import gcd
from secrets import randbelow

from src.models import Scenario
from src.rsa.keygen import GenerationLimit, generate_toy

SCENARIOS = (Scenario.CLOSE_PRIMES, Scenario.FAR_PRIMES, Scenario.SHARED_PRIME)
BITS = 16


@dataclass(frozen=True, slots=True)
class BlindCase:
    id: str
    n: int
    e: int
    ciphertext: int
    peer_n: int
    attempts: int = 0
    solved: bool = False


def create_blind_material() -> tuple[dict, dict]:
    scenario = SCENARIOS[randbelow(len(SCENARIOS))]
    keys = generate_toy(scenario, BITS)
    target = keys[0]
    if len(keys) == 2:
        peer = keys[1]
    else:
        for _ in range(64):
            (peer,) = generate_toy(Scenario.SMALL_MODULUS, BITS)
            if gcd(target.public.modulus, peer.public.modulus) == 1:
                break
        else:
            raise GenerationLimit("Impossible de générer le témoin du défi dans le budget.")
    n, e = target.public.modulus, target.public.exponent
    p, q, d = target.private.p, target.private.q, target.private.exponent
    message = 2 + randbelow(n - 3)
    public = {"n": n, "e": e, "ciphertext": pow(message, e, n), "peer_n": peer.public.modulus}
    answer = {
        "p": p,
        "q": q,
        "phi": (p - 1) * (q - 1),
        "d": d,
        "message": message,
        "scenario": scenario.value,
    }
    return public, answer


def grade_blind(case: BlindCase, answer: dict, submitted: tuple[str, ...]) -> dict[str, bool]:
    if len(submitted) != 5 or any(
        not value.isascii() or not value.isdecimal() or len(value) > 5 for value in submitted
    ):
        raise ValueError("Saisissez cinq entiers décimaux de cinq chiffres au maximum.")
    p, q, phi, d, m = map(int, submitted)
    if not all(0 <= value < case.n for value in (p, q, phi, d, m)):
        raise ValueError("Chaque réponse doit être comprise entre 0 et n − 1.")
    return {
        "facteurs": {p, q} == {answer["p"], answer["q"]},
        "totient": phi == answer["phi"],
        "exposant": d == answer["d"],
        "message": m == answer["message"],
    }

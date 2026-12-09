"""Valide une réponse décimale sans révéler la solution."""

from src.models import Challenge


def validate_answer(challenge: Challenge, answer: str) -> bool:
    value = answer.strip()
    return (
        0 < len(value) <= len(str(challenge.public.modulus))
        and value.isascii()
        and value.isdecimal()
        and int(value) == challenge.expected_ciphertext
    )

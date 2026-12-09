"""Crée un exercice de chiffrement RSA public."""

from secrets import randbelow

from src.models import Challenge, Scenario
from src.rsa.encryption import encrypt_integer
from src.rsa.keygen import generate_toy


def new_challenge() -> Challenge:
    public = generate_toy(Scenario.SMALL_MODULUS, 24)[0].public
    plaintext = 2 + randbelow(public.modulus - 3)
    return Challenge(public, plaintext, encrypt_integer(plaintext, public))

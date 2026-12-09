"""Vérifications sur les exemples fixes du cours, aux opérandes déjà publiés."""

import json
from math import gcd
from typing import NamedTuple

from src.config import ROOT
from src.models import RSAKeyPair, RSAPrivateKey, RSAPublicKey
from src.rsa.decryption import decrypt_integer
from src.rsa.encryption import encrypt_integer
from src.rsa.validation import validate_pair


class RSAVectorCheck(NamedTuple):
    pair: RSAKeyPair
    totient: int
    message: int
    expected_ciphertext: int
    ciphertext: int
    decrypted: int
    valid: bool


def division_example() -> tuple[tuple[int, int, int, int], ...]:
    """Vérifie trois divisions annoncées sur 221, y compris un cas de reste non nul."""
    return tuple((221, divisor, *divmod(221, divisor)) for divisor in (11, 13, 17))


def fermat_example() -> tuple[int, int, int]:
    """Calcule le milieu et la demi-différence des deux facteurs déjà connus."""
    p, q = 13, 17
    return p * q, (p + q) // 2, (q - p) // 2


def gcd_examples() -> tuple[tuple[int, int, int], ...]:
    """Évalue le PGCD sur deux paires fixes, dont une paire première entre elle."""
    return ((143, 187, gcd(143, 187)), (143, 85, gcd(143, 85)))


def load_teaching_vector() -> dict[str, int]:
    return json.loads((ROOT / "data/test_vectors/rsa.json").read_text(encoding="utf-8"))


def rsa_vector_example() -> RSAVectorCheck:
    vector = load_teaching_vector()
    p, q, d = vector["p"], vector["q"], vector["d"]
    pair = RSAKeyPair(RSAPublicKey(vector["n"], vector["e"]), RSAPrivateKey(p, q, d))
    message, expected = vector["message"], vector["ciphertext"]
    ciphertext = encrypt_integer(message, pair.public)
    decrypted = decrypt_integer(expected, pair)
    valid = validate_pair(pair) and ciphertext == expected and decrypted == message
    return RSAVectorCheck(pair, (p - 1) * (q - 1), message, expected, ciphertext, decrypted, valid)

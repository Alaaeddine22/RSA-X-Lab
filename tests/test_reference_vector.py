"""Vérifie le moteur avec les valeurs indépendantes du vecteur public de TP."""

import json

from src.config import ROOT
from src.models import RSAKeyPair, RSAPrivateKey, RSAPublicKey
from src.rsa.decryption import decrypt_integer
from src.rsa.encryption import encrypt_integer
from src.rsa.validation import validate_pair


def test_published_teaching_vector():
    path = ROOT / "data" / "test_vectors" / "rsa.json"
    vector = json.loads(path.read_text(encoding="utf-8"))
    pair = RSAKeyPair(
        RSAPublicKey(vector["n"], vector["e"]),
        RSAPrivateKey(vector["p"], vector["q"], vector["d"]),
    )
    assert validate_pair(pair)
    assert encrypt_integer(vector["message"], pair.public) == vector["ciphertext"]
    assert decrypt_integer(vector["ciphertext"], pair) == vector["message"]

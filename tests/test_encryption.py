from random import Random

import pytest

from src.models import RSAPublicKey, Scenario
from src.rsa.decryption import decrypt_integer, decrypt_oaep, decrypt_text
from src.rsa.encryption import encrypt_integer, encrypt_oaep, encrypt_text
from src.rsa.keygen import generate_reference, generate_toy


@pytest.fixture
def pair():
    return generate_toy(Scenario.SMALL_MODULUS, 16, choose=Random(123).randrange)[0]


def test_round_trip_boundaries(pair):
    for message in (0, 1, 42, pair.public.modulus - 1):
        assert decrypt_integer(encrypt_integer(message, pair.public), pair) == message


@pytest.mark.parametrize("text", ["", "été 🧪", "\0\0a\0", "a" * 256])
def test_text_round_trip(pair, text):
    assert decrypt_text(encrypt_text(text, pair.public), pair) == text


def test_invalid_integer_and_text(pair):
    for message in (-1, pair.public.modulus, True):
        with pytest.raises(ValueError, match="intervalle"):
            encrypt_integer(message, pair.public)
        with pytest.raises(ValueError, match="intervalle"):
            decrypt_integer(message, pair)
    with pytest.raises(ValueError, match="module|Module"):
        encrypt_integer(1, RSAPublicKey(30, 7))
    with pytest.raises(ValueError, match="Exposant"):
        encrypt_integer(1, RSAPublicKey(pair.public.modulus, 4))
    with pytest.raises(ValueError, match="256"):
        encrypt_text("é" * 129, pair)
    with pytest.raises(ValueError, match="Trop"):
        decrypt_text((0,) * 257, pair)
    with pytest.raises(ValueError, match="invalide"):
        decrypt_text((0,), pair)


def test_oaep_uses_random_padding_and_checks_length():
    key = generate_reference()
    first = encrypt_oaep("RSA 🧪", key)
    assert first != encrypt_oaep("RSA 🧪", key)
    assert decrypt_oaep(first, key) == "RSA 🧪"
    assert decrypt_oaep(encrypt_oaep("a" * 190, key), key) == "a" * 190
    with pytest.raises(ValueError, match="190"):
        encrypt_oaep("a" * 191, key)
    with pytest.raises(ValueError):
        decrypt_oaep(first[:-1], key)

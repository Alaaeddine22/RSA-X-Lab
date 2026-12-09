"""Déchiffrement avec la clé privée générée localement."""

from cryptography.hazmat.primitives.asymmetric import rsa

from src.config import MAX_MESSAGE_BYTES
from src.models import RSAKeyPair
from src.rsa.encryption import OAEP, _block_width, _checked_integer, _checked_modulus


def decrypt_integer(ciphertext: int, key: RSAKeyPair) -> int:
    modulus = _checked_modulus(key.public.modulus)
    exponent = key.private.exponent
    if type(exponent) is not int or not 0 < exponent < modulus:
        raise ValueError("Exposant privé invalide.")
    return pow(_checked_integer(ciphertext, modulus), exponent, modulus)


def decrypt_text(ciphertext: tuple[int, ...], key: RSAKeyPair) -> str:
    width = _block_width(key.public.modulus)
    if len(ciphertext) > (MAX_MESSAGE_BYTES + width - 1) // width:
        raise ValueError("Trop de blocs chiffrés.")
    payload = bytearray()
    for index, block in enumerate(ciphertext):
        value = decrypt_integer(block, key)
        encoded = value.to_bytes((value.bit_length() + 7) // 8)
        size = len(encoded) - 1
        if not encoded.startswith(b"\x01") or not 1 <= size <= width:
            raise ValueError("Bloc chiffré invalide.")
        if index < len(ciphertext) - 1 and size != width:
            raise ValueError("La taille d’un bloc intermédiaire est invalide.")
        payload.extend(encoded[1:])
    if len(payload) > MAX_MESSAGE_BYTES:
        raise ValueError("Message reconstitué trop long.")
    return payload.decode("utf-8")


def decrypt_oaep(ciphertext: bytes, private: rsa.RSAPrivateKey) -> str:
    return private.decrypt(ciphertext, OAEP).decode("utf-8")

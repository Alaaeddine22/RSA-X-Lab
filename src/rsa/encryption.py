"""RSA entier pour les travaux pratiques et OAEP pour la référence."""

from typing import Final

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from src.config import MAX_MESSAGE_BYTES, TOY_BITS
from src.models import RSAPublicKey

OAEP: Final = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)


def _checked_modulus(modulus: int) -> int:
    if type(modulus) is not int or modulus <= 0 or modulus.bit_length() not in TOY_BITS:
        raise ValueError("Module pédagogique invalide.")
    return modulus


def _block_width(modulus: int) -> int:
    return (_checked_modulus(modulus).bit_length() - 2) // 8


def _checked_integer(value: int, modulus: int) -> int:
    if type(value) is not int or not 0 <= value < modulus:
        raise ValueError("L’entier doit appartenir à l’intervalle [0, n[.")
    return value


def encrypt_integer(message: int, public: RSAPublicKey) -> int:
    modulus = _checked_modulus(public.modulus)
    exponent = public.exponent
    if type(exponent) is not int or not 1 < exponent < modulus or exponent % 2 == 0:
        raise ValueError("Exposant public invalide.")
    return pow(_checked_integer(message, modulus), exponent, modulus)


def encrypt_text(message: str, public: RSAPublicKey) -> tuple[int, ...]:
    payload = message.encode("utf-8")
    if len(payload) > MAX_MESSAGE_BYTES:
        raise ValueError(f"Le message dépasse {MAX_MESSAGE_BYTES} octets UTF-8.")
    width = _block_width(public.modulus)
    return tuple(
        encrypt_integer(int.from_bytes(b"\x01" + payload[start : start + width]), public)
        for start in range(0, len(payload), width)
    )


def encrypt_oaep(message: str, private: rsa.RSAPrivateKey) -> bytes:
    payload = message.encode("utf-8")
    limit = (private.key_size + 7) // 8 - 2 * hashes.SHA256().digest_size - 2
    if len(payload) > limit:
        raise ValueError(f"Le message dépasse {limit} octets UTF-8 pour RSA-OAEP.")
    return private.public_key().encrypt(payload, OAEP)

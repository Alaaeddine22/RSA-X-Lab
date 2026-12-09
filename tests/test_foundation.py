from pathlib import Path

from src.config import RESULTS, TOY_BITS
from src.models import RSAPublicKey


def test_paths_and_bit_sizes():
    assert RESULTS.is_relative_to(Path(__file__).resolve().parents[1])
    assert TOY_BITS == (16, 24, 32, 40, 48, 64)


def test_public_export_uses_decimal_string_for_large_integer():
    public = RSAPublicKey(2**63 + 1, 65537)
    assert public.as_dict() == {"n": "9223372036854775809", "e": 65537, "bits": 64}

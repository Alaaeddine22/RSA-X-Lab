from random import Random

import pytest
from sympy import isprime

from src.config import TOY_BITS
from src.models import Scenario
from src.rsa.keygen import GenerationLimit, generate_reference, generate_toy, reference_public
from src.rsa.validation import validate_pair


@pytest.mark.parametrize("bits", TOY_BITS)
@pytest.mark.parametrize("scenario", tuple(Scenario)[:-1])
def test_toy_scenarios_are_valid_and_reproducible(scenario, bits):
    keys = generate_toy(scenario, bits, choose=Random(101).randrange)
    assert keys == generate_toy(scenario, bits, choose=Random(101).randrange)
    for key in keys:
        p, q, d = key.private.p, key.private.q, key.private.exponent
        assert p != q and isprime(p) and isprime(q)
        assert key.public.modulus.bit_length() == bits
        assert key.public.exponent * d % ((p - 1) * (q - 1)) == 1
        assert validate_pair(key)
    if scenario is Scenario.SHARED_PRIME:
        assert keys[0].private.p == keys[1].private.p
        assert keys[0].public.modulus != keys[1].public.modulus
    if scenario is Scenario.CLOSE_PRIMES:
        assert abs(keys[0].private.p - keys[0].private.q) <= 32


def test_generation_bounds():
    with pytest.raises(ValueError, match="scénario"):
        generate_toy(Scenario.SECURE_REFERENCE, 16)
    with pytest.raises(ValueError, match="Taille"):
        generate_toy(Scenario.SMALL_MODULUS, 17)
    with pytest.raises(GenerationLimit):
        generate_toy(Scenario.SMALL_MODULUS, 16, choose=lambda _: 0)


def test_reference_key_is_2048_bits():
    public = reference_public(generate_reference())
    assert public.modulus.bit_length() == 2048
    assert public.exponent == 65537

from dataclasses import replace
from random import Random

import pytest

from src.models import Scenario
from src.rsa.keygen import generate_toy
from src.rsa.validation import audit_generated, validate_pair


def test_audit_recognizes_anomalies_without_giving_the_factors():
    close = generate_toy(Scenario.CLOSE_PRIMES, 16, choose=Random(7).randrange)
    shared = generate_toy(Scenario.SHARED_PRIME, 16, choose=Random(11).randrange)
    result = audit_generated(close)[0]
    assert result.valid and result.undersized and result.close_primes
    assert not result.repeated_prime
    assert all(report.repeated_prime for report in audit_generated(shared))
    assert not any(report.repeated_prime for report in audit_generated((shared[0], shared[0])))
    with pytest.raises(ValueError):
        audit_generated(())


def test_invalid_pair_modulus_prime_and_exponent():
    pair = generate_toy(Scenario.SMALL_MODULUS, 16, choose=Random(7).randrange)[0]
    assert not validate_pair(
        replace(pair, public=replace(pair.public, modulus=pair.public.modulus + 2))
    )
    assert not validate_pair(replace(pair, private=replace(pair.private, exponent=0)))
    assert not validate_pair(replace(pair, private=replace(pair.private, p=True)))
    assert not validate_pair(replace(pair, private=replace(pair.private, p=pair.private.q)))

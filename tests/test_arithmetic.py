import pytest

from src.arithmetic import (
    MAX_OPERAND,
    euclid_trace,
    fermat_identity,
    parse_candidates,
    verify_divisors,
)


def test_division_uses_the_supplied_numbers_and_tests_only_those_candidates():
    first = verify_divisors(100, (9, 10))
    second = verify_divisors(99, (9, 10))
    assert "quotient 11, reste 1" in first.steps[0]
    assert "quotient 11, reste 0" in second.steps[0]
    assert len(second.steps) == 2 and not second.confirmed
    assert verify_divisors(99, (9,)).confirmed


def test_fermat_identity_changes_with_both_known_factors():
    assert "221 = 221" in fermat_identity(13, 17).summary
    assert "475 = 475" in fermat_identity(19, 25).summary
    assert fermat_identity(25, 19).confirmed


def test_euclid_changes_with_input_and_provides_real_remainders():
    first = euclid_trace(48, 18)
    second = euclid_trace(48, 35)
    assert first.summary == "PGCD(48, 18) = 6"
    assert "quotient 2, reste 12" in first.steps[0]
    assert second.summary == "PGCD(48, 35) = 1"
    assert euclid_trace(MAX_OPERAND, 0).steps == ()


@pytest.mark.parametrize("raw", ["", "2, 3,", "١٣", "2e3", "12345", "1,2,3,4,5,6,7,8,9"])
def test_invalid_candidate_input(raw):
    with pytest.raises(ValueError):
        parse_candidates(raw)


@pytest.mark.parametrize(
    ("calculate", "args"),
    [
        (verify_divisors, (40, (0,))),
        (verify_divisors, (40, ())),
        (verify_divisors, (True, (1,))),
        (verify_divisors, (47053, (211,))),
        (fermat_identity, (14, 17)),
        (euclid_trace, (0, 0)),
        (euclid_trace, (-1, 2)),
        (euclid_trace, (47053, 46910)),
    ],
)
def test_input_validation_and_rsa_size_boundary(calculate, args):
    with pytest.raises(ValueError):
        calculate(*args)
